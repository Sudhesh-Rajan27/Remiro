"""
Mock Interview Router - AI-powered interview practice API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import json
import re
import uuid
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings


router = APIRouter()


# ============= AI Interview Prompts =============

QUESTION_GENERATION_PROMPT = """You are an expert technical interviewer for a {company} {role} position.

Generate {num_questions} interview questions based on:
- Interview Type: {interview_type}
- Difficulty Level: {difficulty}
- Duration: {duration} minutes
- Focus Areas: {focus_areas}

Requirements:
1. Questions should be realistic and commonly asked
2. Match the difficulty level appropriately
3. Include a mix of question types
4. Each question should be clear and specific

CRITICAL JSON FORMATTING RULES:
1. Return ONLY valid JSON - no markdown, no code blocks, no backticks
2. NO apostrophes allowed anywhere (write "do not" not "don't", "it is" not "it's")
3. Use simple words instead of contractions
4. Avoid possessive forms - use "of the" instead
5. Keep all text simple and apostrophe-free

Format:
{{
  "questions": [
    {{
      "question": "Explain the difference between process and thread in operating systems",
      "type": "technical",
      "difficulty": "medium",
      "expected_duration_minutes": 5,
      "key_points": ["Definition of process", "Definition of thread", "Key differences", "Use cases"],
      "hints": ["Think about memory allocation", "Consider context switching"]
    }}
  ]
}}"""

ANSWER_EVALUATION_PROMPT = """You are an expert interviewer evaluating a candidate's response.

QUESTION: {question}
QUESTION TYPE: {question_type}
DIFFICULTY: {difficulty}
KEY POINTS TO COVER: {key_points}

CANDIDATE'S ANSWER: {answer}

Evaluate the answer comprehensively and provide:
1. Score (0-100)
2. What the candidate did well
3. What needs improvement
4. A model answer for comparison
5. Specific actionable feedback

CRITICAL: Return ONLY valid JSON. No markdown, no code blocks, no backticks.
CRITICAL: Escape all quotes in strings. Keep text simple and short.
CRITICAL: Avoid apostrophes - write "do not" not "don't", "it is" not "it's".

Return ONLY valid JSON in this exact format:
{{
  "score": 85,
  "strengths": [
    "Clearly explained core concepts",
    "Provided relevant examples",
    "Good communication structure"
  ],
  "improvements": [
    "Could mention more edge cases",
    "Add real-world applications"
  ],
  "model_answer": "A comprehensive answer covering...",
  "detailed_feedback": "Your answer demonstrated strong understanding of...",
  "key_points_covered": ["point1", "point2"],
  "key_points_missed": ["point3"]
}}"""

OVERALL_FEEDBACK_PROMPT = """You are a senior interviewer providing final feedback after a complete interview.

INTERVIEW DETAILS:
- Role: {role}
- Interview Type: {interview_type}
- Difficulty: {difficulty}
- Questions Asked: {num_questions}
- Overall Score: {overall_score}/100

QUESTION-BY-QUESTION PERFORMANCE:
{performance_summary}

Provide comprehensive final feedback including:
1. Overall assessment
2. Top 3 strengths across all answers
3. Top 3 areas for improvement
4. Specific recommendations for preparation
5. Likelihood of passing (Low/Medium/High)
6. Next steps

CRITICAL: Return ONLY valid JSON. No markdown, no code blocks, no backticks.
CRITICAL: Escape all quotes in strings. Keep text simple and short.
CRITICAL: Avoid apostrophes - write "do not" not "don't", "it is" not "it's".

Return ONLY valid JSON in this exact format:
{{
  "overall_assessment": "The candidate showed...",
  "top_strengths": ["Strength 1", "Strength 2", "Strength 3"],
  "top_improvements": ["Area 1", "Area 2", "Area 3"],
  "recommendations": ["Study X topic", "Practice Y skill", "Review Z concept"],
  "passing_likelihood": "High",
  "technical_rating": 8.5,
  "communication_rating": 7.5,
  "problem_solving_rating": 9.0,
  "readiness_level": "Interview Ready",
  "next_steps": ["Apply to companies", "Do mock interviews with peers"]
}}"""


# ============= Helper Functions =============

def extract_json_from_response(text: str) -> str:
    """Extract and clean JSON from AI response"""
    # Remove markdown code blocks
    text = re.sub(r'^```json\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^```\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE)
    
    # Try to find JSON object
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        text = json_match.group(0)
    
    return text.strip()


# ============= Models =============

class InterviewSetup(BaseModel):
    """Setup configuration for starting a mock interview"""
    role: str
    interview_type: str  # technical, behavioral, system_design, coding, mixed
    difficulty: str  # entry, mid, senior, expert
    company: str = "General"
    duration_minutes: int = 30
    focus_areas: List[str] = []


class QuestionResponse(BaseModel):
    """User's answer to a specific question"""
    question_index: int
    answer: str
    time_spent_seconds: int


class InterviewSubmission(BaseModel):
    """Complete interview submission for evaluation"""
    session_id: str
    responses: List[QuestionResponse]


# ============= Routes =============

@router.post("/start")
async def start_interview(setup: InterviewSetup):
    """Start a new mock interview session and generate questions"""
    try:
        # Initialize Gemini AI
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="Gemini API key not configured")
        
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.5,  # Lower temperature for more consistent JSON
            max_output_tokens=2000
        )
        
        # Determine number of questions based on duration
        num_questions = max(3, setup.duration_minutes // 10)
        
        # Generate questions using AI
        prompt = QUESTION_GENERATION_PROMPT.format(
            company=setup.company,
            role=setup.role,
            interview_type=setup.interview_type,
            difficulty=setup.difficulty,
            duration=setup.duration_minutes,
            focus_areas=", ".join(setup.focus_areas) if setup.focus_areas else "general topics",
            num_questions=num_questions
        )
        
        response = llm.invoke(prompt)
        raw_text = response.content if isinstance(response.content, str) else str(response.content)

        # TEMP: debug logging to inspect AI response format
        print("RAW GEMINI RESPONSE (start):", repr(raw_text[:500]))
        
        # Clean up markdown code blocks first
        response_text = re.sub(r'^```json\s*', '', raw_text, flags=re.MULTILINE)
        response_text = re.sub(r'^```\s*', '', response_text, flags=re.MULTILINE)
        response_text = re.sub(r'\s*```$', '', response_text, flags=re.MULTILINE)
        response_text = response_text.strip()
        
        # Try to extract the JSON object between the first '{' and the last '}'
        match = re.search(r'\{.*\}', response_text, flags=re.DOTALL)
        if match:
            response_text = match.group(0).strip()

        print("CLEANED GEMINI RESPONSE (start):", repr(response_text[:500]))
        
        # Fix common JSON issues
        # Replace smart quotes with regular quotes
        response_text = response_text.replace('"', '"').replace('"', '"')
        response_text = response_text.replace(''', "'").replace(''', "'")
        
        # Remove any apostrophes that might cause issues in JSON strings
        # This is a more aggressive approach - replace possessives and contractions
        common_contractions = {
            "don't": "do not", "doesn't": "does not", "didn't": "did not",
            "won't": "will not", "wouldn't": "would not", "can't": "cannot",
            "couldn't": "could not", "shouldn't": "should not",
            "isn't": "is not", "aren't": "are not", "wasn't": "was not",
            "weren't": "were not", "haven't": "have not", "hasn't": "has not",
            "hadn't": "had not", "you're": "you are", "they're": "they are",
            "we're": "we are", "it's": "it is", "that's": "that is",
            "what's": "what is", "there's": "there is", "here's": "here is",
            "I'm": "I am", "you've": "you have", "we've": "we have",
            "they've": "they have", "I've": "I have", "you'll": "you will",
            "we'll": "we will", "they'll": "they will", "I'll": "I will"
        }
        
        for contraction, expansion in common_contractions.items():
            # Case-insensitive replacement
            response_text = re.sub(r'\b' + re.escape(contraction) + r'\b', expansion, response_text, flags=re.IGNORECASE)
        
        # Try to parse JSON with error handling and retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                questions_data = json.loads(response_text)
                break  # Success!
            except json.JSONDecodeError as e:
                print(f"JSON Parse Attempt {attempt + 1} failed: {str(e)}")
                
                if attempt < max_retries - 1:
                    # Try to fix the JSON by removing problematic characters
                    # Strategy: Parse what we can and reconstruct
                    try:
                        # Use ast.literal_eval as fallback for Python-style strings
                        import ast
                        # Replace single quotes with double quotes for JSON compatibility
                        temp_text = response_text.replace("'", '"')
                        questions_data = json.loads(temp_text)
                        break
                    except:
                        # If still failing, try one more strategy: use regex to extract and rebuild
                        # This is our last resort before giving up
                        if attempt == max_retries - 2:
                            # Generate fallback questions
                            print("WARNING: Using fallback questions due to JSON parse failure")
                            questions_data = {
                                "questions": [
                                    {
                                        "question": f"Describe your experience with {setup.role} responsibilities and how you approach problem-solving in this domain.",
                                        "type": setup.interview_type,
                                        "difficulty": setup.difficulty,
                                        "expected_duration_minutes": 5,
                                        "key_points": ["Experience", "Problem-solving approach", "Domain knowledge"],
                                        "hints": ["Provide specific examples", "Explain your methodology"]
                                    },
                                    {
                                        "question": f"What technical challenges have you faced in {setup.role} work and how did you overcome them?",
                                        "type": setup.interview_type,
                                        "difficulty": setup.difficulty,
                                        "expected_duration_minutes": 5,
                                        "key_points": ["Challenge identification", "Solution approach", "Results"],
                                        "hints": ["Be specific about the technical details", "Highlight your contributions"]
                                    },
                                    {
                                        "question": f"How do you stay updated with the latest trends and technologies in {setup.role}?",
                                        "type": setup.interview_type,
                                        "difficulty": setup.difficulty,
                                        "expected_duration_minutes": 5,
                                        "key_points": ["Learning methods", "Practical application", "Continuous improvement"],
                                        "hints": ["Mention specific resources", "Show passion for learning"]
                                    }
                                ]
                            }
                            break
                else:
                    # Final attempt failed
                    error_snippet = response_text[max(0, e.pos-150):min(len(response_text), e.pos+150)]
                    print(f"Problematic JSON snippet: {repr(error_snippet)}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"AI returned invalid JSON. Please try starting the interview again."
                    )
        
        # Create session
        session_id = str(uuid.uuid4())
        session = {
            "session_id": session_id,
            "setup": setup.dict(),
            "questions": questions_data["questions"],
            "started_at": datetime.now().isoformat(),
            "status": "in_progress"
        }
        
        return {
            "success": True,
            "session_id": session_id,
            "questions": questions_data["questions"],
            "total_questions": len(questions_data["questions"]),
            "estimated_duration": setup.duration_minutes
        }
        
    except json.JSONDecodeError as e:
        # Include a snippet of the problematic JSON to aid debugging
        snippet = getattr(e, "doc", "")[:200] if hasattr(e, "doc") else ""
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse AI response: {str(e)}; snippet: {snippet}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Interview generation failed: {str(e)}"
        )


@router.post("/evaluate")
async def evaluate_interview(submission: InterviewSubmission):
    """Evaluate all answers and provide comprehensive feedback"""
    try:
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="Gemini API key not configured")
        
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.3,  # More consistent for evaluation
            max_output_tokens=3000
        )
        
        # Store all evaluations
        evaluations = []
        total_score = 0
        
        # Evaluate each answer
        for response in submission.responses:
            # Note: In production, you'd retrieve question details from session storage
            # For now, we'll create a simplified evaluation
            
            eval_prompt = ANSWER_EVALUATION_PROMPT.format(
                question=f"Question {response.question_index + 1}",
                question_type="technical",
                difficulty="medium",
                key_points="Core concepts, examples, clarity",
                answer=response.answer[:3000]  # Limit answer length
            )
            
            eval_response = llm.invoke(eval_prompt)
            eval_text = extract_json_from_response(eval_response.content)
            
            try:
                evaluation = json.loads(eval_text)
            except json.JSONDecodeError as e:
                print(f"JSON Parse Error for evaluation: {e}")
                print(f"Raw response (first 500 chars): {eval_text[:500]}")
                # Provide fallback evaluation
                evaluation = {
                    "score": 70,
                    "strengths": ["Provided an answer", "Showed effort"],
                    "improvements": ["Could be more detailed", "Add more examples"],
                    "model_answer": "A comprehensive answer would cover the key concepts systematically.",
                    "detailed_feedback": "Your answer shows understanding but could benefit from more structure and detail.",
                    "key_points_covered": ["Basic concepts"],
                    "key_points_missed": ["Advanced details"]
                }
            evaluation["question_index"] = response.question_index
            evaluation["time_spent"] = response.time_spent_seconds
            
            evaluations.append(evaluation)
            total_score += evaluation["score"]
        
        # Calculate overall score
        overall_score = total_score / len(submission.responses) if submission.responses else 0
        
        # Generate overall feedback
        performance_summary = "\n".join([
            f"Q{e['question_index']+1}: Score {e['score']}/100 - {', '.join(e['strengths'][:2])}"
            for e in evaluations
        ])
        
        final_prompt = OVERALL_FEEDBACK_PROMPT.format(
            role="Software Engineer",
            interview_type="Technical",
            difficulty="Medium",
            num_questions=len(submission.responses),
            overall_score=round(overall_score, 1),
            performance_summary=performance_summary
        )
        
        final_response = llm.invoke(final_prompt)
        final_text = extract_json_from_response(final_response.content)
        
        try:
            final_feedback = json.loads(final_text)
        except json.JSONDecodeError as e:
            print(f"JSON Parse Error for final feedback: {e}")
            print(f"Raw response (first 500 chars): {final_text[:500]}")
            # Provide fallback feedback
            final_feedback = {
                "overall_assessment": f"You completed the interview with an overall score of {round(overall_score, 1)}%. Your responses showed understanding of the topics.",
                "top_strengths": ["Clear communication", "Problem-solving approach", "Technical knowledge"],
                "top_improvements": ["Add more detail", "Provide more examples", "Structure answers better"],
                "recommendations": ["Practice more technical questions", "Study core concepts", "Work on interview communication"],
                "passing_likelihood": "Medium" if overall_score >= 60 else "Low",
                "technical_rating": overall_score / 10,
                "communication_rating": 7.0,
                "problem_solving_rating": 7.0,
                "readiness_level": "Needs Preparation" if overall_score < 70 else "Interview Ready",
                "next_steps": ["Review weak areas", "Practice more interviews", "Study recommended topics"]
            }
        
        return {
            "success": True,
            "session_id": submission.session_id,
            "overall_score": round(overall_score, 1),
            "individual_evaluations": evaluations,
            "final_feedback": final_feedback,
            "completed_at": datetime.now().isoformat()
        }
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse evaluation: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Evaluation failed: {str(e)}"
        )


@router.get("/roles")
async def get_available_roles():
    """Get list of available job roles"""
    return {
        "roles": [
            "Software Engineer",
            "Frontend Developer",
            "Backend Developer",
            "Full-Stack Developer",
            "Data Scientist",
            "Machine Learning Engineer",
            "DevOps Engineer",
            "Product Manager",
            "UX/UI Designer",
            "QA Engineer",
            "System Architect",
            "Database Administrator",
            "Security Engineer"
        ]
    }


@router.get("/interview-types")
async def get_interview_types():
    """Get list of interview types"""
    return {
        "types": [
            {"value": "technical", "label": "Technical Interview", "description": "Technical knowledge and problem-solving"},
            {"value": "behavioral", "label": "Behavioral Interview", "description": "Past experiences and soft skills"},
            {"value": "system-design", "label": "System Design", "description": "Architecture and scalability"},
            {"value": "coding", "label": "Coding Interview", "description": "Data structures and algorithms"},
            {"value": "mixed", "label": "Mixed Interview", "description": "Combination of multiple types"}
        ]
    }
