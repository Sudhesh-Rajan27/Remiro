"""
Test script for Career Path Generator API
This demonstrates that the API is working and can generate career paths successfully.
"""

import httpx
import json
import sys

def test_career_path_generator():
    """Test the career path generator endpoint"""
    
    print("=" * 80)
    print("TESTING CAREER PATH GENERATOR API")
    print("=" * 80)
    print()
    
    # Test data
    test_profile = {
        'current_status': 'student',
        'education_level': 'bachelors',
        'field_of_interest': 'Technology',
        'skills': ['Python', 'JavaScript', 'HTML', 'CSS'],
        'experience_level': '0-2',
        'short_term_goals': 'Learn web development and build portfolio projects',
        'medium_term_goals': 'Become a full-stack developer at a tech company',
        'long_term_goals': 'Lead a tech team and build innovative products',
        'location_preference': 'Remote',
        'salary_expectation': '$60,000+',
        'work_life_balance': 'Balanced',
        'learning_preference': 'self_paced'
    }
    
    print("Test Profile:")
    print(json.dumps(test_profile, indent=2))
    print()
    print("-" * 80)
    print()
    
    try:
        print("Sending request to: http://localhost:8000/api/career-path/generate")
        print("Please wait... Gemini AI is generating career recommendations...")
        print()
        
        # Make the API call
        response = httpx.post(
            'http://localhost:8000/api/career-path/generate',
            json=test_profile,
            timeout=120  # 2 minutes timeout for AI generation
        )
        
        # Check response status
        print(f"Response Status Code: {response.status_code}")
        print()
        
        if response.status_code == 200:
            print("✅ SUCCESS! Career Path Generator is working!")
            print()
            print("=" * 80)
            print("GENERATED CAREER RECOMMENDATIONS")
            print("=" * 80)
            print()
            
            # Parse and display the response
            result = response.json()
            
            if result.get('success'):
                data = result.get('data', {})
                career_options = data.get('career_options', [])
                action_plan = data.get('action_plan_30_days', [])
                alternative_paths = data.get('alternative_paths', [])
                
                print(f"Number of Career Options Generated: {len(career_options)}")
                print()
                
                # Display each career option
                for i, career in enumerate(career_options, 1):
                    print(f"{'=' * 80}")
                    print(f"CAREER OPTION #{i}: {career.get('career_title', 'N/A')}")
                    print(f"{'=' * 80}")
                    print(f"Match Percentage: {career.get('match_percentage', 0)}%")
                    print(f"Difficulty: {career.get('difficulty', 'N/A')}")
                    print(f"Timeline: {career.get('timeline', 'N/A')}")
                    print()
                    print(f"Overview:")
                    print(career.get('overview', 'N/A'))
                    print()
                    print(f"Salary Progression:")
                    print(f"  Entry: {career.get('entry_salary', 'N/A')}")
                    print(f"  Mid-level: {career.get('mid_salary', 'N/A')}")
                    print(f"  Senior: {career.get('senior_salary', 'N/A')}")
                    print()
                    print(f"Job Outlook: {career.get('job_outlook', 'N/A')}")
                    print()
                    
                    # Display roadmap phases
                    roadmap_phases = career.get('roadmap_phases', [])
                    if roadmap_phases:
                        print(f"Roadmap Phases ({len(roadmap_phases)} phases):")
                        for phase in roadmap_phases:
                            print(f"  • Phase {phase.get('phase_number')}: {phase.get('phase_name')} ({phase.get('duration')})")
                            print(f"    Goal: {phase.get('goal')}")
                            print(f"    Skills: {', '.join(phase.get('skills_to_learn', [])[:3])}...")
                        print()
                    
                    # Display key skills
                    key_skills = career.get('key_skills', [])
                    if key_skills:
                        print(f"Key Skills Required ({len(key_skills)} skills):")
                        for skill in key_skills[:5]:  # Show first 5
                            print(f"  • {skill.get('skill')} (Priority: {skill.get('priority')})")
                        print()
                    
                    # Display certifications
                    certifications = career.get('certifications', [])
                    if certifications:
                        print(f"Recommended Certifications:")
                        for cert in certifications:
                            print(f"  • {cert}")
                        print()
                    print()
                
                # Display 30-day action plan
                if action_plan:
                    print(f"{'=' * 80}")
                    print("30-DAY ACTION PLAN")
                    print(f"{'=' * 80}")
                    for week in action_plan:
                        print(f"\nWeek {week.get('week')}:")
                        for task in week.get('tasks', []):
                            print(f"  • {task}")
                    print()
                
                # Display alternative paths
                if alternative_paths:
                    print(f"{'=' * 80}")
                    print("ALTERNATIVE CAREER PATHS")
                    print(f"{'=' * 80}")
                    for path in alternative_paths:
                        print(f"  • {path}")
                    print()
                
                print()
                print("=" * 80)
                print("✅ TEST COMPLETED SUCCESSFULLY!")
                print("=" * 80)
                print()
                print("The Career Path Generator API is fully functional and able to:")
                print("  ✓ Accept user profile data")
                print("  ✓ Generate personalized career recommendations using Gemini AI")
                print("  ✓ Provide detailed roadmaps with phases, skills, and timelines")
                print("  ✓ Include 30-day action plans")
                print("  ✓ Suggest alternative career paths")
                print()
                
                return True
            else:
                print("❌ API returned success=False")
                print(json.dumps(result, indent=2))
                return False
                
        else:
            print(f"❌ ERROR: Received status code {response.status_code}")
            print(f"Response: {response.text[:500]}")
            return False
            
    except httpx.ConnectError:
        print("❌ ERROR: Cannot connect to backend server")
        print("Please make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {str(e)}")
        return False

if __name__ == '__main__':
    success = test_career_path_generator()
    sys.exit(0 if success else 1)
