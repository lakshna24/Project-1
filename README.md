# Student Performance Predictor & Career Guidance System

A comprehensive web application built with Flask that predicts student performance using rule-based scoring and provides personalized career guidance with detailed roadmaps.

## 🌟 Features

### Core Functionality
- **Performance Prediction**: Rule-based scoring system with weighted components
- **Career Guidance**: Personalized 6-12 month roadmaps based on area of interest
- **Multiple Export Options**: Download reports as PDF or Excel
- **Modern UI**: Responsive Bootstrap 5 interface with animations and charts
- **Demo Profiles**: Pre-loaded sample profiles for testing

### Key Components
- **Weighted Scoring System**: CGPA (35%), Attendance (15%), Projects (15%), Internships (10%), Skills (10%), Certifications (5%), Soft Skills (10%)
- **Performance Categories**: High Performer (≥80), Above Average (65-79), Average (50-64), Needs Improvement (<50)
- **11 Areas of Interest**: AI, ML, Deep Learning, Data Engineering, UI/UX, IoT, Network Security, Mobile Development, Game Development, Big Data, Project Management
- **4 Career Types**: Industry, Research, Startups, Freelance

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   cd student-performance-predictor
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 📊 How It Works

### Scoring Logic

The system uses a weighted scoring approach where each component is normalized to a 0-100 scale:

#### Component Weights (Configurable)
```python
weights = {
    'cgpa': 0.35,           # 35% - Academic performance
    'attendance': 0.15,     # 15% - Class participation
    'projects': 0.15,       # 15% - Practical experience
    'internships': 0.10,    # 10% - Industry exposure
    'skills_breadth': 0.10, # 10% - Technical skills diversity
    'certifications': 0.05, # 5%  - Professional certifications
    'soft_skills': 0.10     # 10% - Communication & teamwork
}
```

#### Missing Data Handling
- If CGPA or Attendance is missing, the system automatically adjusts weights proportionally
- Scores are calculated from available components and scaled appropriately
- Clear documentation shows which components contributed to the final score

#### Normalization Examples
- **CGPA**: 8.5/10 → 85/100
- **Attendance**: 92% → 92/100
- **Projects**: 4 projects → normalized against max of 10 → 40/100
- **Skills**: 6 unique skills → normalized against max of 20 → 30/100

### Roadmap Generation

The system generates personalized roadmaps based on:

1. **Area of Interest**: Determines foundational skills, resources, and projects
2. **Performance Category**: Affects timeline length and project complexity
3. **Career Type**: Influences advice and focus areas

#### Timeline Structure
- **High Performers**: 8 months, advanced projects, research opportunities
- **Above Average**: 10 months, intermediate projects, skill deepening
- **Average**: 12 months, foundation strengthening, certification focus
- **Needs Improvement**: 12 months, basic skill building, guided learning

## 🎯 Usage Examples

### Demo Profiles

The application includes three pre-configured demo profiles:

1. **High Performer (Alice)**: CGPA 9.0, 4 projects, 2 internships, AI focus
2. **UI/UX Beginner (Bob)**: CGPA 7.0, 1 project, 0 internships, UI/UX focus
3. **Security Starter (Charlie)**: CGPA 6.0, 0 projects, 0 internships, Network Security focus

### API Usage

The application also provides a JSON API endpoint:

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "cgpa": 8.5,
    "attendance": 85,
    "projects": 3,
    "internships": 1,
    "skills": "Python, JavaScript, SQL",
    "area_of_interest": "Machine Learning",
    "career_type": "Industry",
    "soft_skills": 4
  }'
```

## 🧪 Testing

### Running Tests

```bash
# Install test dependencies (included in requirements.txt)
pip install pytest pytest-flask

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_utils.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

### Test Coverage

The test suite includes:
- **Unit Tests**: Core logic, scoring algorithms, roadmap generation
- **Integration Tests**: Complete workflows, API endpoints
- **Edge Cases**: Missing data, invalid inputs, extreme values
- **Demo Profile Tests**: Validation of sample data

#### Key Test Cases
- **Case A**: High performer with complete data → Expected: High Performer category
- **Case B**: Missing CGPA handling → Expected: Proportional scoring
- **Case C**: Low performance profile → Expected: Needs Improvement category

## ⚙️ Configuration

### Modifying Weights

To change the scoring weights, edit the `CONFIG` dictionary in `utils.py`:

```python
CONFIG = {
    'weights': {
        'cgpa': 0.40,        # Increase CGPA importance
        'attendance': 0.10,   # Decrease attendance importance
        'projects': 0.20,     # Increase project importance
        # ... other weights
    }
}
```

### Adding New Areas of Interest

1. Add the new area to the `areas_of_interest` list in `CONFIG`
2. Add a corresponding template in `ROADMAP_TEMPLATES`
3. Include foundational skills, resources, projects, and certifications

### Performance Categories

Modify thresholds in `CONFIG`:

```python
'performance_categories': {
    'Excellent': 90,      # New top tier
    'High Performer': 75, # Adjusted threshold
    'Above Average': 60,
    'Average': 40,
    'Needs Improvement': 0
}
```

## 📁 Project Structure

```
student-performance-predictor/
├── app.py                 # Main Flask application
├── utils.py              # Core logic and algorithms
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── templates/           # HTML templates
│   ├── layout.html      # Base template
│   ├── index.html       # Input form
│   ├── result.html      # Results display
│   └── error.html       # Error handling
├── static/              # Static assets
│   ├── css/
│   │   └── style.css    # Custom styles
│   └── js/
│       └── main.js      # JavaScript enhancements
└── tests/               # Test suite
    ├── __init__.py
    ├── test_utils.py    # Utility function tests
    └── test_app.py      # Flask application tests
```

## 🔧 Advanced Features

### PDF Report Generation

Reports include:
- Student information summary
- Performance score breakdown
- Component analysis table
- Roadmap summary with certifications and job titles

### Excel Export

Multi-sheet workbook with:
- **Sheet 1**: Student Information
- **Sheet 2**: Performance Analysis with component scores
- **Sheet 3**: Detailed Career Roadmap

### Database Integration (Optional)

The application is designed to work without persistent storage, but includes commented code for SQLite integration:

```python
# Uncomment in utils.py to enable database storage
def init_database():
    # Creates SQLite database for storing student records
    pass

def save_student_data(student_data, score, category):
    # Saves assessment results to database
    pass
```

## 🎨 UI/UX Features

### Modern Design Elements
- **Gradient Backgrounds**: Eye-catching color schemes
- **Smooth Animations**: CSS transitions and Chart.js visualizations
- **Responsive Design**: Mobile-friendly Bootstrap 5 layout
- **Interactive Charts**: Radar chart for performance visualization
- **Progress Bars**: Animated component score displays

### Accessibility
- **ARIA Labels**: Screen reader support
- **Keyboard Navigation**: Full keyboard accessibility
- **High Contrast Support**: Respects user preferences
- **Reduced Motion**: Honors prefers-reduced-motion settings

## 🚀 Deployment

### Local Development
```bash
python app.py
# Runs on http://localhost:5000 with debug mode
```

### Production Deployment

1. **Set environment variables**:
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-secret-key-here
   ```

2. **Use a production WSGI server**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. **Configure reverse proxy** (nginx example):
   ```nginx
   location / {
       proxy_pass http://127.0.0.1:8000;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
   }
   ```

## 🔒 Security & Privacy

### Data Handling
- **No Persistent Storage**: Student data is not stored by default
- **Session-Based**: Data exists only during the user session
- **Optional Database**: Commented code requires explicit consent
- **No External APIs**: All processing happens locally

### Security Features
- **Input Validation**: Comprehensive form validation
- **CSRF Protection**: Flask-WTF integration ready
- **XSS Prevention**: Jinja2 auto-escaping enabled
- **Error Handling**: Graceful error management

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure you're in the correct directory and virtual environment is activated
   pip install -r requirements.txt
   ```

2. **PDF/Excel Export Not Working**
   ```bash
   # Install optional dependencies
   pip install reportlab openpyxl
   ```

3. **Port Already in Use**
   ```bash
   # Change port in app.py or kill existing process
   app.run(port=5001)
   ```

4. **Template Not Found**
   ```bash
   # Ensure templates directory exists and contains all HTML files
   mkdir templates static/css static/js
   ```

### Debug Mode

Enable detailed error messages:
```python
app.run(debug=True)
```

## 📈 Performance Optimization

### Recommendations
- **Caching**: Implement Redis for session storage in production
- **CDN**: Use CDN for Bootstrap and Chart.js in production
- **Compression**: Enable gzip compression
- **Database**: Add database for analytics and user tracking

### Monitoring
- Built-in performance logging
- Error tracking and reporting
- Form submission timing

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Run the test suite
5. Submit a pull request

### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings to functions
- Include type hints where appropriate

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues, questions, or contributions:
1. Check the troubleshooting section
2. Review existing issues
3. Create a new issue with detailed information
4. Include error messages and system information

## 🔮 Future Enhancements

### Planned Features
- **Machine Learning Integration**: Replace rule-based scoring with ML models
- **User Authentication**: Multi-user support with profiles
- **Analytics Dashboard**: Aggregate statistics and trends
- **API Expansion**: RESTful API with authentication
- **Mobile App**: React Native or Flutter companion app
- **Integration**: LMS and university system integration

### Technical Improvements
- **Database Migration**: PostgreSQL/MySQL support
- **Microservices**: Split into separate services
- **Docker**: Containerization for easy deployment
- **CI/CD**: Automated testing and deployment pipeline

---

**Built with ❤️ using Flask, Bootstrap 5, and modern web technologies.**
