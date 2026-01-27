"""
Career Path Generator Router - AI-powered career path planning and recommendations
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import json
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings


router = APIRouter()


# ============= AI Career Path Generation Prompt =============

CAREER_PATH_PROMPT = """You are an expert career counselor with deep knowledge of various industries, career trajectories, and skill development paths.

Analyze the user's profile and generate 3-5 personalized career path recommendations.

USER PROFILE:
- Current Status: {current_status}
- Education Level: {education_level}
- Field of Interest: {field_of_interest}
- Current Skills: {skills}
- Experience Level: {experience_level}
- Short-term Goals (1-2 years): {short_term_goals}
- Medium-term Goals (3-5 years): {medium_term_goals}
- Long-term Goals (5+ years): {long_term_goals}
- Location Preference: {location_preference}
- Salary Expectation: {salary_expectation}
- Work-Life Balance Priority: {work_life_balance}
- Learning Preference: {learning_preference}

Generate career recommendations with:
1. 3-5 career paths ranked by match percentage
2. For each path: detailed roadmap, skills needed, timeline, salary projections
3. Immediate 30-day action plan

Return ONLY valid JSON in this exact structure (no backticks, no explanation, no comments).
Ensure all strings are properly escaped and do not contain unescaped newlines or quotes.
{{
  "career_options": [
    {{
      "career_title": "Full-Stack Developer",
      "match_percentage": 87,
      "overview": "Why this fits your profile...",
      "timeline": "2-3 years to mid-level",
      "entry_salary": "$60,000 - $80,000",
      "mid_salary": "$90,000 - $120,000",
      "senior_salary": "$120,000 - $160,000",
      "roadmap_phases": [
        {{
          "phase_number": 1,
          "phase_name": "Foundation",
          "duration": "Months 1-6",
          "goal": "Master core fundamentals",
          "skills_to_learn": ["JavaScript ES6+", "React", "Node.js"],
          "resources": ["freeCodeCamp", "The Odin Project"],
          "projects": ["Portfolio Website", "Todo App", "Weather App"],
          "milestones": ["Complete 3 projects", "Join 2 communities"]
        }}
      ],
      "key_skills": [
        {{"skill": "JavaScript", "priority": "High", "current_level": "Beginner", "target_level": "Advanced"}},
        {{"skill": "React", "priority": "High", "current_level": "None", "target_level": "Intermediate"}}
      ],
      "certifications": ["AWS Certified Developer", "MongoDB Associate"],
      "difficulty": "Medium",
      "job_outlook": "Excellent - High demand, growing market"
    }}
  ],
  "action_plan_30_days": [
    {{"week": 1, "tasks": ["Set up dev environment", "Complete JS basics course"]}},
    {{"week": 2, "tasks": ["Build first project", "Learn Git basics"]}}
  ],
  "alternative_paths": ["Frontend Developer", "Backend Developer", "Mobile Developer"]
}}"""


# ============= Models =============

class UserProfile(BaseModel):
    """Comprehensive user profile for career path generation"""
    current_status: str  # student, working, career_changer, unemployed
    education_level: str  # high_school, bachelors, masters, phd, self_taught
    field_of_interest: str  # technology, healthcare, business, creative, engineering
    skills: List[str]
    experience_level: str  # 0-2, 2-5, 5-10, 10+
    short_term_goals: str
    medium_term_goals: str
    long_term_goals: str
    location_preference: str = "Flexible"
    salary_expectation: str = "Market rate"
    work_life_balance: str = "Balanced"
    learning_preference: str  # self_paced, structured, bootcamp, traditional


class CareerPathResponse(BaseModel):
    """Response model for career path generation"""
    career_options: List[Dict[str, Any]]
    action_plan_30_days: List[Dict[str, Any]]
    alternative_paths: List[str]




# ============= Routes =============

@router.post("/generate")
async def generate_career_paths(profile: UserProfile):
    """Generate AI-powered personalized career paths based on user profile"""
    try:
        # Initialize Gemini AI
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="Gemini API key not configured")
        
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7,  # More creative for career recommendations
            max_output_tokens=16000  # Significantly increased to prevent truncation
        )
        
        # Prepare prompt with user profile
        prompt = CAREER_PATH_PROMPT.format(
            current_status=profile.current_status,
            education_level=profile.education_level,
            field_of_interest=profile.field_of_interest,
            skills=", ".join(profile.skills) if profile.skills else "None specified",
            experience_level=profile.experience_level,
            short_term_goals=profile.short_term_goals,
            medium_term_goals=profile.medium_term_goals,
            long_term_goals=profile.long_term_goals,
            location_preference=profile.location_preference,
            salary_expectation=profile.salary_expectation,
            work_life_balance=profile.work_life_balance,
            learning_preference=profile.learning_preference
        )
        
        # Get AI response
        response = llm.invoke(prompt)
        raw_text = response.content if isinstance(response.content, str) else str(response.content)

        # TEMP: debug logging to inspect AI response format
        print("RAW CAREER PATH GEMINI RESPONSE (start):", repr(raw_text[:500]))
        print("RAW CAREER PATH GEMINI RESPONSE (end):", repr(raw_text[-500:]) if len(raw_text) > 500 else repr(raw_text))

        # Remove markdown code blocks first
        response_text = re.sub(r'^```json\s*', '', raw_text, flags=re.MULTILINE)
        response_text = re.sub(r'^```\s*', '', response_text, flags=re.MULTILINE)
        response_text = re.sub(r'\s*```$', '', response_text, flags=re.MULTILINE)
        response_text = response_text.strip()

        # Try to extract the JSON object between the first '{' and the last '}'
        # This handles cases where there's extra text before/after the JSON
        match = re.search(r'\{.*\}', response_text, flags=re.DOTALL)
        if match:
            response_text = match.group(0).strip()
        else:
            # If no match, use the cleaned text as-is
            response_text = response_text.strip()

        print("CLEANED CAREER PATH GEMINI RESPONSE (start):", repr(response_text[:500]))
        print("CLEANED CAREER PATH GEMINI RESPONSE (end):", repr(response_text[-500:]) if len(response_text) > 500 else repr(response_text))
        print("CLEANED RESPONSE LENGTH:", len(response_text))
        
        # Enhanced truncation detection and handling
        if not response_text.strip().startswith('{'):
            raise HTTPException(
                status_code=500,
                detail=f"AI response does not start with JSON object. Start: {response_text[:200]}"
            )
        if not response_text.strip().endswith('}'):
            print(f"WARNING: Response does not end with '}}' - might be truncated. Length: {len(response_text)}")
            print(f"WARNING: This suggests token limit was hit. Consider increasing max_output_tokens.")
            # Try to find the last complete closing brace
            last_brace = response_text.rfind('}')
            if last_brace > 0:
                response_text = response_text[:last_brace + 1]
                print(f"Attempting to use truncated JSON ending at position: {last_brace}")
            else:
                raise HTTPException(
                    status_code=500,
                    detail=f"AI response appears incomplete (no closing brace found). Response length: {len(response_text)}. This likely indicates token limit was exceeded. End: {response_text[-200:]}"
                )

        # Parse JSON with better error handling
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError as e:
            # Provide more context about the error
            error_pos = e.pos if hasattr(e, 'pos') else None
            snippet_start = max(0, (error_pos or 0) - 200) if error_pos else 0
            snippet_end = min(len(response_text), (error_pos or 0) + 200) if error_pos else len(response_text)
            snippet = response_text[snippet_start:snippet_end]
            
            print(f"JSON Parse Error at position {error_pos}: {str(e)}")
            print(f"Error snippet: {repr(snippet)}")
            
            raise HTTPException(
                status_code=500,
                detail=f"Failed to parse AI response: {str(e)}; Position: {error_pos}; Snippet: {snippet[:300]}"
            )
        
        return {
            "success": True,
            "data": result
        }
        
    except HTTPException:
        # Re-raise HTTPExceptions (like our JSON parse errors)
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Career path generation failed: {str(e)}"
        )


@router.get("/fields/list")
async def get_fields_of_interest():
    """Get list of available fields of interest"""
    return {
        "fields": [
            "Technology",
            "Healthcare",
            "Business & Finance",
            "Creative Arts & Design",
            "Engineering",
            "Education",
            "Marketing & Sales",
            "Data & Analytics",
            "Human Resources",
            "Legal",
            "Science & Research",
            "Operations & Logistics"
        ]
    }


@router.get("/industries/list")
async def get_industries():
    """Get list of industries for career path planning"""
    return {
        "industries": [
            "Technology",
            "Finance & Banking",
            "Healthcare",
            "E-commerce",
            "Education",
            "Gaming",
            "Media & Entertainment",
            "Manufacturing",
            "Consulting",
            "Government",
            "Non-profit",
            "Startup"
        ]
    }
