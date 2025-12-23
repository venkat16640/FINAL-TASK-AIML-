"""
TF-IDF Vectorizer Module
Handles document vectorization and similarity calculations
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class ResumeVectorizer:
    """
    TF-IDF Vectorizer for resume and job description comparison.
    """
    
    def __init__(self, max_features=5000, ngram_range=(1, 2)):
        """
        Initialize the TF-IDF vectorizer.
        
        Args:
            max_features (int): Maximum number of features
            ngram_range (tuple): N-gram range for feature extraction
        """
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            ngram_range=ngram_range,
            stop_words='english',
            lowercase=True
        )
        self.is_fitted = False
    
    def fit_transform(self, documents):
        """
        Fit the vectorizer and transform documents.
        
        Args:
            documents (list): List of document texts
            
        Returns:
            sparse matrix: TF-IDF vectors
        """
        vectors = self.vectorizer.fit_transform(documents)
        self.is_fitted = True
        return vectors
    
    def transform(self, documents):
        """
        Transform documents using fitted vectorizer.
        
        Args:
            documents (list): List of document texts
            
        Returns:
            sparse matrix: TF-IDF vectors
        """
        if not self.is_fitted:
            raise ValueError("Vectorizer must be fitted before transform")
        return self.vectorizer.transform(documents)
    
    def get_feature_names(self):
        """Get feature names from the vectorizer."""
        if not self.is_fitted:
            raise ValueError("Vectorizer must be fitted first")
        return self.vectorizer.get_feature_names_out()


def calculate_cosine_similarity(job_vector, resume_vectors):
    """
    Calculate cosine similarity between job description and resumes.
    
    Args:
        job_vector: TF-IDF vector of job description
        resume_vectors: TF-IDF vectors of resumes
        
    Returns:
        numpy array: Similarity scores
    """
    similarities = cosine_similarity(job_vector, resume_vectors)
    return similarities.flatten()


def vectorize_and_compare(job_description, resumes):
    """
    Vectorize job description and resumes, then calculate similarities.
    
    Args:
        job_description (str): Job description text
        resumes (list): List of resume texts
        
    Returns:
        numpy array: Similarity scores for each resume
    """
    # Combine all documents for fitting
    all_documents = [job_description] + resumes
    
    # Create and fit vectorizer
    vectorizer = ResumeVectorizer()
    vectors = vectorizer.fit_transform(all_documents)
    
    # Split vectors
    job_vector = vectors[0:1]
    resume_vectors = vectors[1:]
    
    # Calculate similarities
    similarities = calculate_cosine_similarity(job_vector, resume_vectors)
    
    return similarities


def extract_important_terms(text, vectorizer, top_n=20):
    """
    Extract the most important terms from a document based on TF-IDF scores.
    
    Args:
        text (str): Document text
        vectorizer (ResumeVectorizer): Fitted vectorizer
        top_n (int): Number of top terms to return
        
    Returns:
        list: Top N important terms with their scores
    """
    if not vectorizer.is_fitted:
        raise ValueError("Vectorizer must be fitted first")
    
    vector = vectorizer.transform([text])
    feature_names = vectorizer.get_feature_names()
    
    # Get non-zero features
    non_zero_indices = vector.nonzero()[1]
    scores = vector.toarray().flatten()
    
    # Sort by score
    term_scores = [(feature_names[i], scores[i]) for i in non_zero_indices]
    term_scores.sort(key=lambda x: x[1], reverse=True)
    
    return term_scores[:top_n]
