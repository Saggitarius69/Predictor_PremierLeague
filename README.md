# Premier League Match Predictor

A machine learning web application that predicts Premier League match outcomes using historical data and multiple ML algorithms.

## 🚀 Features

- **Multiple ML Models**: Logistic Regression, SVM, and Random Forest algorithms
- **Real-time Predictions**: Web interface for instant match outcome predictions
- **Historical Data Analysis**: Built on comprehensive Premier League statistics
- **Performance Monitoring**: Detailed logging and performance metrics
- **Responsive Design**: Modern web interface with interactive visualizations
- **Docker Support**: Containerized deployment ready
- **Production Ready**: Comprehensive error handling and security features

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Machine Learning**: scikit-learn, pandas, numpy
- **Frontend**: HTML5, CSS3, JavaScript
- **Deployment**: Docker, Gunicorn, Nginx
- **Data Processing**: pandas, numpy
- **Visualization**: matplotlib, seaborn (in notebooks)

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git

## 🔧 Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd premier-league-predictor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

5. **Train the models** (if not already trained)
   ```bash
   python train_models.py
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

The application will be available at `http://localhost:5000`

### Docker Deployment

1. **Build the Docker image**
   ```bash
   docker build -t premier-league-predictor .
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

## 🎯 Usage

### Web Interface

1. Navigate to the home page
2. Click "Make Prediction" 
3. Enter match statistics:
   - Home/Away team goals, shots, corners
   - Cards, fouls, and other match metrics
4. Select prediction model
5. View prediction results with confidence scores

### API Endpoints

- `GET /` - Home page
- `GET /predict` - Prediction form
- `POST /predict` - Submit prediction request
- `GET /health` - Health check endpoint
- `GET /api/models` - Available models information

## 📊 Model Performance

The application uses three trained models:

- **Logistic Regression**: Fast, interpretable baseline model
- **SVM**: Support Vector Machine for complex decision boundaries  
- **Random Forest**: Ensemble method for robust predictions

Each model is evaluated on accuracy, precision, recall, and F1-score metrics.

## 🔧 Configuration

Key configuration options in `.env`:

```env
FLASK_ENV=development          # Environment mode
SECRET_KEY=your-secret-key     # Flask secret key
HOST=127.0.0.1                # Server host
PORT=5000                      # Server port
LOG_LEVEL=INFO                 # Logging level
MODELS_DIR=models              # Model storage directory
DATA_DIR=data                  # Data directory
```

## 📁 Project Structure

```
premier-league-predictor/
├── app.py                     # Main Flask application
├── config.py                  # Configuration management
├── train_models.py            # Model training script
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # Docker composition
├── Dockerfile                 # Docker configuration
├── .env.example              # Environment template
├── data/                     # Dataset storage
├── models/                   # Trained ML models
├── static/                   # CSS, JS, images
├── templates/                # HTML templates
├── utils/                    # Utility functions
├── logs/                     # Application logs
└── notebooks/                # Jupyter notebooks
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
python -m pytest

# Run specific test files
python test_complete_system.py
python test_api_validation.py
python test_error_handling.py
```

## 📈 Performance Monitoring

The application includes comprehensive logging:

- **Application logs**: General application events
- **Error logs**: Error tracking and debugging
- **Performance logs**: Request timing and resource usage
- **Prediction logs**: ML model prediction history
- **Security logs**: Authentication and security events

## 🔒 Security Features

- Environment-based configuration
- Input validation and sanitization
- Rate limiting (configurable)
- CORS protection
- Secure headers
- Error handling without information leakage

## 🚀 Deployment

### Production Deployment

1. Set environment to production:
   ```env
   FLASK_ENV=production
   SECRET_KEY=your-secure-secret-key
   ```

2. Use Gunicorn for production server:
   ```bash
   gunicorn -c gunicorn_config.py app:app
   ```

3. Configure Nginx as reverse proxy (nginx.conf provided)

### Docker Production

```bash
docker-compose -f docker-compose.yml up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Premier League for historical match data
- scikit-learn community for ML algorithms
- Flask community for web framework
- Contributors and testers

## 📞 Support

For support and questions:

- Create an issue in the repository
- Check the documentation in `/docs`
- Review the error handling guide

## 🔄 Version History

- **v1.0.0** - Initial release with basic prediction functionality
- **v1.1.0** - Added multiple ML models and improved UI
- **v1.2.0** - Enhanced error handling and logging
- **v1.3.0** - Docker support and production optimizations

---

Made with ❤️ for Premier League fans and data science enthusiasts