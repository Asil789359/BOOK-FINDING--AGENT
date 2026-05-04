from flask import Flask, render_template, request, jsonify
import requests
import json
from typing import Dict, List, Optional
import re
from urllib.parse import quote

app = Flask(__name__)

class BookFindingAgent:
    def __init__(self):
        self.google_books_api_key = None  # You'll need to add your API key
        self.base_url = "https://www.googleapis.com/books/v1/volumes"
    
    def search_books(self, query: str, max_results: int = 10) -> List[Dict]:
        """Search for books using Google Books API"""
        try:
            params = {
                'q': query,
                'maxResults': max_results,
                'printType': 'books',
                'orderBy': 'relevance'
            }
            
            if self.google_books_api_key:
                params['key'] = self.google_books_api_key
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            books = []
            
            for item in data.get('items', []):
                volume_info = item.get('volumeInfo', {})
                sale_info = item.get('saleInfo', {})
                
                book = {
                    'title': volume_info.get('title', 'N/A'),
                    'authors': volume_info.get('authors', ['Unknown']),
                    'publisher': volume_info.get('publisher', 'N/A'),
                    'publishedDate': volume_info.get('publishedDate', 'N/A'),
                    'description': volume_info.get('description', 'No description available'),
                    'isbn': self._get_isbn(volume_info),
                    'categories': volume_info.get('categories', []),
                    'pageCount': volume_info.get('pageCount', 'N/A'),
                    'language': volume_info.get('language', 'en'),
                    'previewLink': volume_info.get('previewLink', ''),
                    'infoLink': volume_info.get('infoLink', ''),
                    'coverImage': volume_info.get('imageLinks', {}).get('thumbnail', ''),
                    'isEbook': sale_info.get('isEbook', False),
                    'saleability': sale_info.get('saleability', 'NOT_FOR_SALE'),
                    'buyLink': sale_info.get('buyLink', ''),
                    'webReaderLink': volume_info.get('webReaderLink', ''),
                    'pdfAvailable': volume_info.get('accessInfo', {}).get('pdf', {}).get('isAvailable', False),
                    'pdfLink': volume_info.get('accessInfo', {}).get('pdf', {}).get('acsTokenLink', ''),
                    'epubAvailable': volume_info.get('accessInfo', {}).get('epub', {}).get('isAvailable', False),
                    'epubLink': volume_info.get('accessInfo', {}).get('epub', {}).get('acsTokenLink', '')
                }
                
                # Generate purchase links
                book['purchaseLinks'] = self._generate_purchase_links(book)
                
                # Generate summary if description is too long
                book['summary'] = self._generate_summary(book['description'])
                
                books.append(book)
            
            return books
            
        except requests.exceptions.RequestException as e:
            return {'error': f'API request failed: {str(e)}'}
        except Exception as e:
            return {'error': f'An error occurred: {str(e)}'}
    
    def _get_isbn(self, volume_info: Dict) -> str:
        """Extract ISBN from volume info"""
        industry_identifiers = volume_info.get('industryIdentifiers', [])
        for identifier in industry_identifiers:
            if identifier.get('type') in ['ISBN_13', 'ISBN_10']:
                return identifier.get('identifier', '')
        return ''
    
    def _generate_purchase_links(self, book: Dict) -> Dict[str, str]:
        """Generate purchase links for various platforms"""
        title = book['title']
        authors = ', '.join(book['authors']) if book['authors'] else ''
        
        # Amazon search link
        amazon_query = quote(f"{title} {authors}")
        amazon_link = f"https://www.amazon.com/s?k={amazon_query}"
        
        # Barnes & Noble search link
        bn_query = quote(f"{title} {authors}")
        bn_link = f"https://www.barnesandnoble.com/s/{bn_query}"
        
        # Book Depository search link
        bd_query = quote(f"{title} {authors}")
        bd_link = f"https://www.bookdepository.com/search?searchTerm={bd_query}"
        
        # Google Books purchase link if available
        google_books_link = book.get('buyLink', book.get('infoLink', ''))
        
        return {
            'amazon': amazon_link,
            'barnes_noble': bn_link,
            'book_depository': bd_link,
            'google_books': google_books_link
        }
    
    def _generate_summary(self, description: str, max_length: int = 300) -> str:
        """Generate a concise summary from the book description"""
        if not description or description == 'No description available':
            return 'No summary available'
        
        # Clean up the description
        description = re.sub(r'\s+', ' ', description).strip()
        
        # If description is already short enough, return as is
        if len(description) <= max_length:
            return description
        
        # Find the last complete sentence within the limit
        sentences = description.split('. ')
        summary = ''
        
        for sentence in sentences:
            if len(summary + sentence + '. ') <= max_length:
                summary += sentence + '. '
            else:
                break
        
        if not summary:
            # If no sentence fits, truncate at word boundary
            summary = description[:max_length].rsplit(' ', 1)[0] + '...'
        
        return summary.strip()
    
    def get_book_details(self, book_id: str) -> Dict:
        """Get detailed information about a specific book"""
        try:
            params = {'q': f'isbn:{book_id}'} if len(book_id) in [10, 13] else {'q': book_id}
            
            if self.google_books_api_key:
                params['key'] = self.google_books_api_key
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('items'):
                book_data = data['items'][0]
                return self.search_books(book_data.get('id', ''))[0]
            else:
                return {'error': 'Book not found'}
                
        except Exception as e:
            return {'error': f'Failed to get book details: {str(e)}'}

# Initialize the agent
book_agent = BookFindingAgent()

@app.route('/')
def index():
    """Main page with search interface"""
    return render_template('index.html')

@app.route('/search')
def search():
    """API endpoint for book search"""
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'error': 'Please provide a search query'})
    
    results = book_agent.search_books(query)
    
    if isinstance(results, dict) and 'error' in results:
        return jsonify(results)
    
    return jsonify({'books': results, 'query': query, 'total': len(results)})

@app.route('/book/<book_id>')
def book_details(book_id):
    """Get detailed information about a specific book"""
    details = book_agent.get_book_details(book_id)
    return jsonify(details)

@app.route('/summary')
def generate_summary():
    """Generate AI-powered summary for a book"""
    book_id = request.args.get('book_id', '')
    if not book_id:
        return jsonify({'error': 'Book ID is required'})
    
    # This would integrate with an AI service for enhanced summaries
    # For now, we'll use the existing summary generation
    book_details = book_agent.get_book_details(book_id)
    
    if 'error' in book_details:
        return jsonify(book_details)
    
    return jsonify({
        'summary': book_details.get('summary', ''),
        'description': book_details.get('description', ''),
        'title': book_details.get('title', ''),
        'authors': book_details.get('authors', [])
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
