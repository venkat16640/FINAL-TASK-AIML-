"""
Text Preprocessor using SpaCy
Handles text cleaning, tokenization, and entity extraction
"""
import re
import spacy

# Load SpaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # If model not found, download it
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")


# Common technical skills for matching
TECHNICAL_SKILLS = {
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust',
    'php', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'sql', 'nosql', 'html', 'css',
    'react', 'angular', 'vue', 'node.js', 'nodejs', 'express', 'django', 'flask',
    'spring', 'hibernate', 'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
    'pandas', 'numpy', 'matplotlib', 'seaborn', 'opencv', 'nlp', 'machine learning',
    'deep learning', 'ai', 'artificial intelligence', 'data science', 'data analysis',
    'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'jenkins', 'ci/cd',
    'git', 'github', 'gitlab', 'bitbucket', 'jira', 'agile', 'scrum', 'devops',
    'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch', 'kafka', 'rabbitmq',
    'rest', 'api', 'graphql', 'microservices', 'linux', 'unix', 'bash', 'powershell',
    'tableau', 'power bi', 'excel', 'spark', 'hadoop', 'hive', 'airflow', 'etl',
    'figma', 'photoshop', 'illustrator', 'ui/ux', 'ux design', 'ui design',
    'selenium', 'cypress', 'jest', 'junit', 'pytest', 'testing', 'qa', 'automation'
}


def clean_text(text):
    """
    Clean and normalize text content.
    
    Args:
        text (str): Raw text
        
    Returns:
        str: Cleaned text
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove phone numbers
    text = re.sub(r'\b\d{10,}\b', '', text)
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '', text)
    
    # Remove special characters but keep spaces
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def preprocess_text(text):
    """
    Preprocess text using SpaCy for NLP tasks.
    Tokenizes, lemmatizes, and removes stopwords.
    
    Args:
        text (str): Input text
        
    Returns:
        str: Preprocessed text
    """
    # Clean the text first
    cleaned_text = clean_text(text)
    
    # Process with SpaCy
    doc = nlp(cleaned_text)
    
    # Extract lemmatized tokens, removing stopwords and punctuation
    tokens = [
        token.lemma_ for token in doc
        if not token.is_stop and not token.is_punct and len(token.text) > 2
    ]
    
    return ' '.join(tokens)


def extract_skills(text):
    """
    Extract technical skills from resume text.
    
    Args:
        text (str): Resume text
        
    Returns:
        set: Set of identified skills
    """
    text_lower = text.lower()
    found_skills = set()
    
    for skill in TECHNICAL_SKILLS:
        if skill in text_lower:
            found_skills.add(skill)
    
    return found_skills


def extract_experience_years(text):
    """
    Extract years of experience from resume text.
    
    Args:
        text (str): Resume text
        
    Returns:
        int: Estimated years of experience
    """
    patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
        r'experience\s*(?:of\s*)?(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s*(?:in\s*)?(?:the\s*)?(?:industry|field)',
    ]
    
    max_years = 0
    text_lower = text.lower()
    
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            years = int(match)
            if years < 50:  # Sanity check
                max_years = max(max_years, years)
    
    return max_years


def extract_education(text):
    """
    Extract education information from resume text.
    
    Args:
        text (str): Resume text
        
    Returns:
        list: List of education qualifications found
    """
    education_keywords = [
        r'\b(?:bachelor|b\.?s\.?|b\.?a\.?|b\.?tech|b\.?e\.?)\b',
        r'\b(?:master|m\.?s\.?|m\.?a\.?|m\.?tech|m\.?e\.?|mba)\b',
        r'\b(?:ph\.?d\.?|doctorate|doctoral)\b',
        r'\b(?:diploma|certificate|certification)\b'
    ]
    
    text_lower = text.lower()
    found_education = []
    
    for pattern in education_keywords:
        if re.search(pattern, text_lower):
            found_education.append(pattern.replace(r'\b', '').replace('(?:', '').replace(')', '').replace('|', '/'))
    
    return found_education
