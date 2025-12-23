"""
Resume Scoring Module
Implements the weighted scoring algorithm for ranking resumes
"""
import re
from .text_preprocessor import extract_skills, preprocess_text, extract_experience_years
from .vectorizer import vectorize_and_compare


def extract_keywords(job_description):
    """
    Extract important keywords from job description.
    
    Args:
        job_description (str): Job description text
        
    Returns:
        set: Set of important keywords
    """
    # Common technical terms and action words
    text_lower = job_description.lower()
    
    # Extract potential keywords using simple word frequency
    words = re.findall(r'\b[a-z]+\b', text_lower)
    
    # Filter out common words
    stopwords = {
        'the', 'a', 'an', 'and', 'or', 'but', 'is', 'are', 'was', 'were',
        'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
        'will', 'would', 'could', 'should', 'may', 'might', 'must', 'shall',
        'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from', 'as',
        'into', 'through', 'during', 'before', 'after', 'above', 'below',
        'between', 'under', 'again', 'further', 'then', 'once', 'here',
        'there', 'when', 'where', 'why', 'how', 'all', 'each', 'few',
        'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
        'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can',
        'just', 'should', 'now', 'we', 'you', 'your', 'our', 'their',
        'this', 'that', 'these', 'those', 'it', 'its'
    }
    
    keywords = [w for w in words if len(w) > 2 and w not in stopwords]
    
    # Get unique keywords
    return set(keywords)


def calculate_keyword_match_score(resume_text, keywords):
    """
    Calculate how many job keywords appear in the resume.
    
    Args:
        resume_text (str): Resume text
        keywords (set): Set of keywords from job description
        
    Returns:
        float: Match percentage (0-1)
    """
    if not keywords:
        return 0.0
    
    resume_lower = resume_text.lower()
    matches = sum(1 for keyword in keywords if keyword in resume_lower)
    
    return matches / len(keywords)


def calculate_skill_match_score(resume_skills, job_skills):
    """
    Calculate skill matching score between resume and job.
    
    Args:
        resume_skills (set): Skills found in resume
        job_skills (set): Skills required in job description
        
    Returns:
        float: Match percentage (0-1)
    """
    if not job_skills:
        return 0.0
    
    # Find intersection
    matching_skills = resume_skills.intersection(job_skills)
    
    return len(matching_skills) / len(job_skills)


def calculate_overall_score(similarity_score, keyword_score, skill_score, experience_bonus=0):
    """
    Calculate the weighted overall score.
    
    Weights:
    - TF-IDF Similarity: 40%
    - Keyword Match: 35%
    - Skills Match: 25%
    
    Args:
        similarity_score (float): Cosine similarity score (0-1)
        keyword_score (float): Keyword match score (0-1)
        skill_score (float): Skills match score (0-1)
        experience_bonus (float): Bonus for experience match (0-0.1)
        
    Returns:
        float: Overall score (0-100)
    """
    base_score = (
        0.40 * similarity_score +
        0.35 * keyword_score +
        0.25 * skill_score
    )
    
    # Add experience bonus (capped at 10%)
    total_score = base_score + min(experience_bonus, 0.1)
    
    # Convert to percentage and cap at 100
    return min(total_score * 100, 100)


def rank_resumes(resumes_data, job_description):
    """
    Main ranking function that processes and ranks all resumes.
    
    Args:
        resumes_data (list): List of dicts with 'filename' and 'text' keys
        job_description (str): Job description text
        
    Returns:
        list: Ranked list of resume results with scores and details
    """
    if not resumes_data or not job_description:
        return []
    
    # Extract skills and keywords from job description
    job_skills = extract_skills(job_description)
    job_keywords = extract_keywords(job_description)
    
    # Preprocess job description
    processed_job = preprocess_text(job_description)
    
    # Process all resumes
    processed_resumes = []
    resume_skills_list = []
    
    for resume in resumes_data:
        processed_text = preprocess_text(resume['text'])
        processed_resumes.append(processed_text)
        
        skills = extract_skills(resume['text'])
        resume_skills_list.append(skills)
    
    # Calculate TF-IDF similarities
    similarities = vectorize_and_compare(processed_job, processed_resumes)
    
    # Calculate scores for each resume
    results = []
    
    for i, resume in enumerate(resumes_data):
        # Get individual scores
        similarity_score = float(similarities[i])
        keyword_score = calculate_keyword_match_score(resume['text'], job_keywords)
        skill_score = calculate_skill_match_score(resume_skills_list[i], job_skills)
        
        # Experience bonus
        experience_years = extract_experience_years(resume['text'])
        experience_bonus = min(experience_years * 0.01, 0.1)  # 1% per year, max 10%
        
        # Calculate overall score
        overall_score = calculate_overall_score(
            similarity_score,
            keyword_score,
            skill_score,
            experience_bonus
        )
        
        # Compile result
        result = {
            'filename': resume['filename'],
            'overall_score': round(overall_score, 2),
            'similarity_score': round(similarity_score * 100, 2),
            'keyword_score': round(keyword_score * 100, 2),
            'skill_score': round(skill_score * 100, 2),
            'skills_found': list(resume_skills_list[i]),
            'matching_skills': list(resume_skills_list[i].intersection(job_skills)),
            'experience_years': experience_years
        }
        
        results.append(result)
    
    # Sort by overall score (descending)
    results.sort(key=lambda x: x['overall_score'], reverse=True)
    
    # Add rank
    for i, result in enumerate(results):
        result['rank'] = i + 1
    
    return results
