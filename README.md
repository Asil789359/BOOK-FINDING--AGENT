# Book Finding Agent

A comprehensive web-based book finding agent that searches for books, provides purchase links, PDF availability, and generates summaries.

## Features

- 🔍 **Book Search**: Search by title, author, or ISBN using Google Books API
- 📚 **Detailed Information**: Get comprehensive book details including descriptions, categories, and metadata
- 🛒 **Purchase Links**: Direct links to Amazon, Barnes & Noble, Book Depository, and Google Books
- 📖 **Digital Options**: Check for PDF, EPUB availability and online reading options
- 📝 **Smart Summaries**: AI-powered concise summaries of book descriptions
- 🎨 **Modern UI**: Beautiful, responsive interface with Tailwind CSS
- ⚡ **Fast Search**: Real-time search with loading indicators

## Installation

1. **Clone or download the project files**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

### Basic Search
1. Enter a book title, author name, or ISBN in the search box
2. Click the search button or press Enter
3. Browse through the results

### Quick Search
Use the quick search buttons for popular searches:
- Harry Potter
- Stephen King
- Python Programming
- Artificial Intelligence

### Book Details
1. Click on any book card to view detailed information
2. Access purchase links from various retailers
3. Check for digital versions (PDF/EPUB)
4. Read online previews when available

### Purchase Options
Each book includes links to:
- **Amazon**: Search and purchase on Amazon
- **Barnes & Noble**: Find on Barnes & Noble
- **Book Depository**: International shipping options
- **Google Books**: Direct purchase from Google

## API Integration

The application uses the Google Books API for book information. While the API works without a key for basic usage, you can add your own API key for higher limits:

1. Get a free API key from [Google Books API](https://developers.google.com/books/docs/v1/using)
2. Update the `app.py` file:
   ```python
   self.google_books_api_key = "YOUR_API_KEY_HERE"
   ```

## Project Structure

```
BOOK FINDING  AGENT/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/
    └── index.html        # Main web interface
```

## Technical Details

- **Backend**: Flask web framework
- **Frontend**: HTML5, Tailwind CSS, JavaScript
- **API**: Google Books API
- **Features**: Book search, purchase links, digital availability, summaries

## Customization

### Adding More Retailers
To add more purchase links, modify the `_generate_purchase_links` method in `app.py`:

```python
def _generate_purchase_links(self, book: Dict) -> Dict[str, str]:
    # ... existing code ...
    
    # Add new retailer
    new_retailer_query = quote(f"{title} {authors}")
    new_retailer_link = f"https://new-retailer.com/search?q={new_retailer_query}"
    
    return {
        # ... existing links ...
        'new_retailer': new_retailer_link
    }
```

### Modifying Search Results
Adjust the search parameters in the `search_books` method:
- `max_results`: Number of results to return
- `orderBy`: Sort by relevance, newest, etc.
- `printType`: Books, magazines, etc.

## Troubleshooting

### Common Issues

1. **"API request failed" error**: 
   - Check your internet connection
   - Verify Google Books API is accessible

2. **No search results**:
   - Try different search terms
   - Check spelling of book titles/authors

3. **Images not loading**:
   - Some books may not have cover images
   - Check if image URLs are accessible

## Contributing

Feel free to enhance the application with:
- More book retailers
- User reviews integration
- Reading lists functionality
- Advanced filtering options
- AI-powered book recommendations

## License

This project is open source and available under the MIT License.
