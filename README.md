# 🎯 AI-Powered Resume Ranker

An intelligent resume ranking system that uses **Natural Language Processing (NLP)** to match and rank resumes against job descriptions. Built with Flask, SpaCy, and Scikit-learn.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3+-green.svg)
![SpaCy](https://img.shields.io/badge/SpaCy-3.5+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## ✨ Features

- 📄 **Multi-format Support** - Upload resumes in PDF, DOCX, DOC, or TXT formats
- 🤖 **NLP-based Matching** - Uses SpaCy and TF-IDF vectorization for intelligent text analysis
- 📊 **Smart Ranking** - Ranks candidates based on similarity scores with job descriptions
- 📑 **Report Generation** - Export results as PDF or CSV reports
- 🎨 **Modern UI** - Clean, responsive web interface
- ⚡ **Real-time Processing** - Fast resume analysis and ranking

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Flask (Python) |
| NLP | SpaCy |
| ML | Scikit-learn (TF-IDF) |
| PDF Processing | PyPDF2 |
| DOCX Processing | python-docx |
| Report Generation | ReportLab |
| Data Handling | Pandas |

---

## 📁 Project Structure

```
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Main UI template
├── static/
│   ├── css/
│   │   └── style.css       # Stylesheets
│   └── js/
│       └── app.js          # Frontend JavaScript
├── utils/
│   ├── pdf_extractor.py    # Resume text extraction
│   ├── scorer.py           # Resume ranking logic
│   ├── vectorizer.py       # TF-IDF vectorization
│   ├── text_preprocessor.py# Text cleaning & preprocessing
│   └── report_generator.py # PDF/CSV report generation
├── uploads/                # Uploaded resumes (temporary)
├── reports/                # Generated reports
└── sample_data/            # Sample resumes for testing
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/venkat16640/FINAL-TASK-AIML-.git
   cd FINAL-TASK-AIML-
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download SpaCy language model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open in browser**
   ```
   http://localhost:5000
   ```

---

## 📖 How to Use

1. **Upload Resumes** - Drag and drop or select multiple resume files
2. **Enter Job Details** - Provide job title and detailed job description
3. **Analyze** - Click "Rank Resumes" to process
4. **View Results** - See ranked candidates with similarity scores
5. **Export** - Download results as PDF or CSV report

---

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main application UI |
| POST | `/api/upload` | Upload resume files |
| POST | `/api/rank` | Rank resumes against job description |
| GET | `/api/download/<id>/<type>` | Download report (pdf/csv) |
| DELETE | `/api/clear/<session_id>` | Clear session data |

---

## 📊 How It Works

1. **Text Extraction** - Extracts text content from uploaded resume files
2. **Preprocessing** - Cleans and normalizes text (tokenization, lemmatization, stopword removal)
3. **Vectorization** - Converts text to TF-IDF vectors
4. **Similarity Calculation** - Computes cosine similarity between resumes and job description
5. **Ranking** - Sorts candidates by similarity score
6. **Report Generation** - Creates detailed PDF/CSV reports

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Venkat** - [GitHub Profile](https://github.com/venkat16640)

---

<p align="center">
  Made with ❤️ for AI/ML Final Task
</p>
