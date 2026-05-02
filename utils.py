"""
Student Performance Predictor & Career Guidance System - Core Utilities
This module contains the rule-based scoring logic and roadmap generation functions.
"""

from typing import Dict, List, Tuple, Optional, Any
import logging

# Configuration - Easy to modify weights and roadmap templates
CONFIG = {
    'weights': {
        'cgpa': 0.35,
        'attendance': 0.15,
        'projects': 0.15,
        'internships': 0.10,
        'skills_breadth': 0.10,
        'certifications': 0.05,
        'soft_skills': 0.10
    },
    'performance_categories': {
        'High Performer': 80,
        'Above Average': 65,
        'Average': 50,
        'Needs Improvement': 0
    },
    'areas_of_interest': [
        'Internet of Things', 'UI/UX', 'Artificial Intelligence (AI)', 
        'Deep Learning', 'Machine Learning', 'Data Engineering', 
        'Big Data Technologies', 'Network Security', 'Mobile App Development', 
        'Game Development', 'Project Management'
    ],
    'career_types': ['Industry', 'Research', 'Startups', 'Freelance']
}

# Roadmap templates for each area of interest
ROADMAP_TEMPLATES = {
    'Internet of Things': {
        'foundational_skills': [
            'Embedded Systems Programming (C/C++)',
            'Microcontroller Programming (Arduino, Raspberry Pi)',
            'Sensor Integration and Data Collection',
            'Wireless Communication Protocols (WiFi, Bluetooth, LoRa)',
            'Cloud Platforms (AWS IoT, Google Cloud IoT)'
        ],
        'resources': [
            {'name': 'Arduino Official Documentation and Tutorials', 'url': 'https://docs.arduino.cc/learn/'},
            {'name': 'Coursera: Introduction to the Internet of Things', 'url': 'https://www.coursera.org/specializations/internet-of-things'},
            {'name': 'edX: Internet of Things Programming', 'url': 'https://www.edx.org/learn/internet-of-things'},
            {'name': 'YouTube: Great Scott! Electronics Tutorials', 'url': 'https://www.youtube.com/c/greatscottlab'}
        ],
        'projects': {
            'beginner': ['Smart Home Automation System', 'Weather Monitoring Station'],
            'intermediate': ['Industrial IoT Dashboard', 'Smart Agriculture System'],
            'advanced': ['Edge Computing IoT Solution', 'IoT Security Framework']
        },
        'certifications': [
            {'name': 'AWS IoT Learning Plan', 'url': 'https://explore.skillbuilder.aws/learn/learning_plan/view/1145/iot-foundations-learning-plan'},
            {'name': 'Cisco IoT Fundamentals', 'url': 'https://www.netacad.com/courses/iot'}
        ],
        'job_titles': ['IoT Developer', 'Embedded Systems Engineer', 'IoT Solutions Architect'],
        'soft_skills': ['Problem-solving', 'System thinking', 'Technical communication']
    },
    'UI/UX': {
        'foundational_skills': [
            'Design Principles and Color Theory',
            'User Research and Persona Development',
            'Wireframing and Prototyping',
            'HTML5, CSS3, and Responsive Design',
            'JavaScript and Frontend Frameworks'
        ],
        'resources': [
            {'name': 'Figma - Learn Design', 'url': 'https://www.figma.com/resources/learn-design/'},
            {'name': 'Google UX Design Certificate (Coursera)', 'url': 'https://www.coursera.org/professional-certificates/google-ux-design'},
            {'name': 'freeCodeCamp - Responsive Web Design', 'url': 'https://www.freecodecamp.org/learn/2022/responsive-web-design/'},
            {'name': 'Nielsen Norman Group - UX Articles', 'url': 'https://www.nngroup.com/articles/'}
        ],
        'projects': {
            'beginner': ['Personal Portfolio Website', 'Mobile App Mockup'],
            'intermediate': ['E-commerce Website Redesign', 'User Research Case Study'],
            'advanced': ['Complete UX Audit and Redesign', 'Design System Creation']
        },
        'certifications': [
            {'name': 'Google UX Design Certificate', 'url': 'https://www.coursera.org/professional-certificates/google-ux-design'},
            {'name': 'Adobe Certified Expert', 'url': 'https://experienceleague.adobe.com/docs/certification/program/overview.html'}
        ],
        'job_titles': ['UI/UX Designer', 'Product Designer', 'User Researcher'],
        'soft_skills': ['Empathy', 'Creative thinking', 'Collaboration']
    },
    'Artificial Intelligence (AI)': {
        'foundational_skills': [
            'Python Programming and Libraries (NumPy, Pandas)',
            'Statistics and Probability',
            'Machine Learning Algorithms',
            'Neural Networks and Deep Learning',
            'AI Ethics and Responsible AI'
        ],
        'resources': [
            {'name': "Andrew Ng's Machine Learning Course (Coursera)", 'url': 'https://www.coursera.org/learn/machine-learning'},
            {'name': 'Fast.ai - Practical Deep Learning', 'url': 'https://course.fast.ai/'},
            {'name': 'Kaggle Learn - Free Micro-courses', 'url': 'https://www.kaggle.com/learn'},
            {'name': 'Papers With Code - Latest AI Research', 'url': 'https://paperswithcode.com/'}
        ],
        'projects': {
            'beginner': ['Iris Classification', 'Chatbot with NLP'],
            'intermediate': ['Computer Vision Application', 'Recommendation System'],
            'advanced': ['Multi-modal AI System', 'AI Research Paper Implementation']
        },
        'certifications': [
            {'name': 'TensorFlow Developer Certificate', 'url': 'https://www.tensorflow.org/certificate'},
            {'name': 'AWS Certified Machine Learning – Specialty', 'url': 'https://aws.amazon.com/certification/certified-machine-learning-specialty/'}
        ],
        'job_titles': ['AI Engineer', 'Machine Learning Engineer', 'AI Researcher'],
        'soft_skills': ['Analytical thinking', 'Research skills', 'Continuous learning']
    },
    'Deep Learning': {
        'foundational_skills': [
            'Advanced Python and Mathematical Foundations',
            'Neural Network Architectures',
            'TensorFlow and PyTorch Frameworks',
            'Computer Vision and NLP',
            'Model Optimization and Deployment'
        ],
        'resources': [
            {'name': 'Deep Learning Specialization (Coursera)', 'url': 'https://www.coursera.org/specializations/deep-learning'},
            {'name': 'PyTorch Tutorials and Documentation', 'url': 'https://pytorch.org/tutorials/'},
            {'name': 'Distill.pub - Visual Explanations', 'url': 'https://distill.pub/'},
            {'name': 'arXiv - Latest Research Papers', 'url': 'https://arxiv.org/'}
        ],
        'projects': {
            'beginner': ['Image Classification with CNN', 'Text Generation with RNN'],
            'intermediate': ['Object Detection System', 'Sentiment Analysis API'],
            'advanced': ['Generative AI Application', 'Research Paper Implementation']
        },
        'certifications': [
            {'name': 'TensorFlow Developer Certificate', 'url': 'https://www.tensorflow.org/certificate'},
            {'name': 'NVIDIA Deep Learning Institute', 'url': 'https://www.nvidia.com/en-us/training/'}
        ],
        'job_titles': ['Deep Learning Engineer', 'Computer Vision Engineer', 'NLP Engineer'],
        'soft_skills': ['Mathematical reasoning', 'Research methodology', 'Innovation']
    },
    'Machine Learning': {
        'foundational_skills': [
            'Statistics and Data Analysis',
            'Python/R Programming',
            'Supervised and Unsupervised Learning',
            'Feature Engineering and Selection',
            'Model Evaluation and Validation'
        ],
        'resources': [
            {'name': 'Scikit-learn Documentation and Tutorials', 'url': 'https://scikit-learn.org/stable/user_guide.html'},
            {'name': 'Kaggle Courses and Competitions', 'url': 'https://www.kaggle.com/learn'},
            {'name': 'Elements of Statistical Learning (Free PDF)', 'url': 'https://hastie.su.domains/ElemStatLearn/'},
            {'name': 'Machine Learning Yearning by Andrew Ng', 'url': 'https://www.deeplearning.ai/resources/machine-learning-yearning/'}
        ],
        'projects': {
            'beginner': ['House Price Prediction', 'Customer Segmentation'],
            'intermediate': ['Fraud Detection System', 'A/B Testing Framework'],
            'advanced': ['AutoML Pipeline', 'MLOps Implementation']
        },
        'certifications': [
            {'name': 'Google Cloud Machine Learning Engineer', 'url': 'https://cloud.google.com/certification/machine-learning-engineer'},
            {'name': 'Microsoft Azure AI Engineer', 'url': 'https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-engineer/'}
        ],
        'job_titles': ['ML Engineer', 'Data Scientist', 'ML Ops Engineer'],
        'soft_skills': ['Data intuition', 'Business acumen', 'Communication']
    },
    'Data Engineering': {
        'foundational_skills': [
            'SQL and Database Management',
            'Python/Scala Programming',
            'ETL/ELT Processes',
            'Big Data Technologies (Spark, Hadoop)',
            'Cloud Data Platforms'
        ],
        'resources': [
            {'name': 'Apache Spark Official Documentation', 'url': 'https://spark.apache.org/docs/latest/'},
            {'name': 'Google Cloud Data Engineering Course', 'url': 'https://www.coursera.org/professional-certificates/gcp-data-engineering'},
            {'name': 'The Data Engineering Cookbook', 'url': 'https://github.com/andkret/Cookbook'},
            {'name': 'Airflow Documentation and Tutorials', 'url': 'https://airflow.apache.org/docs/'}
        ],
        'projects': {
            'beginner': ['Data Pipeline with Python', 'SQL Database Design'],
            'intermediate': ['Real-time Data Streaming', 'Data Warehouse Design'],
            'advanced': ['Distributed Data Processing', 'Data Lake Architecture']
        },
        'certifications': [
            {'name': 'Google Cloud Professional Data Engineer', 'url': 'https://cloud.google.com/certification/data-engineer'},
            {'name': 'AWS Certified Data Analytics – Specialty', 'url': 'https://aws.amazon.com/certification/certified-data-analytics-specialty/'}
        ],
        'job_titles': ['Data Engineer', 'Big Data Engineer', 'Data Architect'],
        'soft_skills': ['System design', 'Problem-solving', 'Attention to detail']
    },
    'Big Data Technologies': {
        'foundational_skills': [
            'Distributed Computing Concepts',
            'Hadoop Ecosystem (HDFS, MapReduce)',
            'Apache Spark and Kafka',
            'NoSQL Databases (MongoDB, Cassandra)',
            'Data Visualization Tools'
        ],
        'resources': [
            {'name': 'Cloudera Big Data Training', 'url': 'https://www.cloudera.com/about/training.html'},
            {'name': 'Apache Foundation Documentation', 'url': 'https://www.apache.org/'},
            {'name': 'Cognitive Class (IBM) - Big Data', 'url': 'https://cognitiveclass.ai/'},
            {'name': 'Hadoop: The Definitive Guide', 'url': 'https://www.oreilly.com/library/view/hadoop-the-definitive/9781491901687/'}
        ],
        'projects': {
            'beginner': ['Log Analysis with Spark', 'NoSQL Database Design'],
            'intermediate': ['Real-time Analytics Dashboard', 'Data Lake Implementation'],
            'advanced': ['Distributed ML Pipeline', 'Big Data Security Framework']
        },
        'certifications': [
            {'name': 'Cloudera Certifications', 'url': 'https://www.cloudera.com/services/training/certification.html'},
            {'name': 'Hortonworks (Legacy) / Cloudera', 'url': 'https://www.cloudera.com/services/training/certification.html'}
        ],
        'job_titles': ['Big Data Engineer', 'Data Platform Engineer', 'Hadoop Developer'],
        'soft_skills': ['Systems thinking', 'Scalability mindset', 'Performance optimization']
    },
    'Network Security': {
        'foundational_skills': [
            'Network Protocols and Architecture',
            'Cybersecurity Fundamentals',
            'Penetration Testing and Ethical Hacking',
            'Security Tools (Wireshark, Nmap, Metasploit)',
            'Incident Response and Forensics'
        ],
        'resources': [
            {'name': 'OWASP Web Security Testing Guide', 'url': 'https://owasp.org/www-project-web-security-testing-guide/'},
            {'name': 'Cybrary - Free Cybersecurity Training', 'url': 'https://www.cybrary.it/'},
            {'name': 'SANS Institute Resources', 'url': 'https://www.sans.org/resources/'},
            {'name': 'Kali Linux Documentation', 'url': 'https://www.kali.org/docs/'}
        ],
        'projects': {
            'beginner': ['Network Vulnerability Scanner', 'Basic Firewall Configuration'],
            'intermediate': ['Penetration Testing Lab', 'Security Monitoring System'],
            'advanced': ['Advanced Threat Detection', 'Security Framework Implementation']
        },
        'certifications': [
            {'name': 'CompTIA Security+', 'url': 'https://www.comptia.org/certifications/security'},
            {'name': 'Certified Ethical Hacker (CEH)', 'url': 'https://www.eccouncil.org/programs/certified-ethical-hacker-ceh/'}
        ],
        'job_titles': ['Security Analyst', 'Penetration Tester', 'Security Engineer'],
        'soft_skills': ['Attention to detail', 'Ethical mindset', 'Continuous vigilance']
    },
    'Mobile App Development': {
        'foundational_skills': [
            'Mobile Development Fundamentals',
            'Native Development (iOS/Android)',
            'Cross-platform Frameworks (React Native, Flutter)',
            'Mobile UI/UX Design Principles',
            'App Store Optimization and Deployment'
        ],
        'resources': [
            {'name': 'Flutter Documentation and Codelabs', 'url': 'https://docs.flutter.dev/'},
            {'name': 'React Native Official Tutorial', 'url': 'https://reactnative.dev/docs/getting-started'},
            {'name': 'Apple Developer Documentation', 'url': 'https://developer.apple.com/documentation/'},
            {'name': 'Android Developer Guides', 'url': 'https://developer.android.com/guide'}
        ],
        'projects': {
            'beginner': ['To-Do List App', 'Weather App with API'],
            'intermediate': ['Social Media App Clone', 'E-commerce Mobile App'],
            'advanced': ['Real-time Chat Application', 'AR/VR Mobile Experience']
        },
        'certifications': [
            {'name': 'Google Associate Android Developer', 'url': 'https://developers.google.com/certification/associate-android-developer'},
            {'name': 'App Development with Swift Certification', 'url': 'https://www.apple.com/education/k12/certification/'}
        ],
        'job_titles': ['Mobile App Developer', 'iOS Developer', 'Android Developer'],
        'soft_skills': ['User-centric thinking', 'Adaptability', 'Performance optimization']
    },
    'Game Development': {
        'foundational_skills': [
            'Game Design Principles',
            'Programming Languages (C#, C++, Python)',
            'Game Engines (Unity, Unreal Engine)',
            '3D Modeling and Animation',
            'Game Physics and Mathematics'
        ],
        'resources': [
            {'name': 'Unity Learn - Free Game Development Courses', 'url': 'https://learn.unity.com/'},
            {'name': 'Unreal Engine Documentation', 'url': 'https://docs.unrealengine.com/'},
            {'name': 'Brackeys YouTube Channel', 'url': 'https://www.youtube.com/user/Brackeys'},
            {'name': 'Game Programming Patterns', 'url': 'https://gameprogrammingpatterns.com/'}
        ],
        'projects': {
            'beginner': ['2D Platformer Game', 'Simple Puzzle Game'],
            'intermediate': ['3D Adventure Game', 'Multiplayer Game Prototype'],
            'advanced': ['VR/AR Game Experience', 'Game Engine Component']
        },
        'certifications': [
            {'name': 'Unity Certified Developer', 'url': 'https://unity.com/products/unity-certifications'},
            {'name': 'Unreal Engine Training', 'url': 'https://www.unrealengine.com/en-US/training'}
        ],
        'job_titles': ['Game Developer', 'Game Designer', 'Technical Artist'],
        'soft_skills': ['Creativity', 'Persistence', 'Team collaboration']
    },
    'Project Management': {
        'foundational_skills': [
            'Project Management Methodologies (Agile, Scrum)',
            'Risk Management and Quality Assurance',
            'Stakeholder Communication',
            'Budget and Resource Planning',
            'Project Management Tools (Jira, Trello, MS Project)'
        ],
        'resources': [
            {'name': 'PMI Project Management Resources', 'url': 'https://www.pmi.org/learning'},
            {'name': 'Scrum.org - Scrum Guide and Training', 'url': 'https://scrumguides.org/'},
            {'name': 'Coursera Project Management Courses', 'url': 'https://www.coursera.org/certificates/project-management'},
            {'name': 'Atlassian Agile Coach Resources', 'url': 'https://www.atlassian.com/agile'}
        ],
        'projects': {
            'beginner': ['Personal Project Portfolio', 'Team Collaboration Tool Setup'],
            'intermediate': ['Cross-functional Project Leadership', 'Process Improvement Initiative'],
            'advanced': ['Enterprise Project Management', 'Organizational Change Management']
        },
        'certifications': [
            {'name': 'PMP (Project Management Professional)', 'url': 'https://www.pmi.org/certifications/project-management-pmp'},
            {'name': 'Certified ScrumMaster (CSM)', 'url': 'https://www.scrumalliance.org/get-certified/scrum-master-track/certified-scrummaster'}
        ],
        'job_titles': ['Project Manager', 'Scrum Master', 'Program Manager'],
        'soft_skills': ['Leadership', 'Communication', 'Strategic thinking']
    }
}


def normalize_score(value: float, min_val: float, max_val: float) -> float:
    """Normalize a value to 0-100 scale."""
    if max_val == min_val:
        return 100.0
    return max(0, min(100, ((value - min_val) / (max_val - min_val)) * 100))


def calculate_performance_score(student_data: Dict[str, Any]) -> Tuple[float, Dict[str, float], str]:
    """
    Calculate student performance score using rule-based weighted scoring.
    
    Args:
        student_data: Dictionary containing student information
        
    Returns:
        Tuple of (final_score, component_scores, explanation)
    """
    weights = CONFIG['weights']
    component_scores = {}
    available_weights = 0
    
    # CGPA Score (0-10 scale)
    if student_data.get('cgpa') is not None and student_data['cgpa'] > 0:
        cgpa_score = normalize_score(student_data['cgpa'], 0, 10)
        component_scores['cgpa'] = cgpa_score
        available_weights += weights['cgpa']
    
    # Attendance Score (0-100 scale)
    if student_data.get('attendance') is not None and student_data['attendance'] >= 0:
        attendance_score = normalize_score(student_data['attendance'], 0, 100)
        component_scores['attendance'] = attendance_score
        available_weights += weights['attendance']
    
    # Projects Score (normalize based on reasonable max of 10 projects)
    projects_score = normalize_score(student_data.get('projects', 0), 0, 10)
    component_scores['projects'] = projects_score
    available_weights += weights['projects']
    
    # Internships Score (normalize based on reasonable max of 5 internships)
    internships_score = normalize_score(student_data.get('internships', 0), 0, 5)
    component_scores['internships'] = internships_score
    available_weights += weights['internships']
    
    # Skills Breadth Score (count unique skills, max 20)
    skills_list = []
    if student_data.get('skills'):
        skills_list = [skill.strip().lower() for skill in student_data['skills'].split(',') if skill.strip()]
    skills_score = normalize_score(len(set(skills_list)), 0, 20)
    component_scores['skills_breadth'] = skills_score
    available_weights += weights['skills_breadth']
    
    # Certifications Score (normalize based on reasonable max of 10)
    cert_count = student_data.get('certifications', 0)
    if isinstance(cert_count, str):
        # If certifications is a string, count comma-separated items
        cert_count = len([cert.strip() for cert in cert_count.split(',') if cert.strip()])
    certifications_score = normalize_score(cert_count, 0, 10)
    component_scores['certifications'] = certifications_score
    available_weights += weights['certifications']
    
    # Soft Skills Score (1-5 scale)
    soft_skills_score = normalize_score(student_data.get('soft_skills', 1), 1, 5)
    component_scores['soft_skills'] = soft_skills_score
    available_weights += weights['soft_skills']
    
    # Calculate weighted final score, adjusting weights for missing components
    final_score = 0
    for component, score in component_scores.items():
        adjusted_weight = weights[component] / available_weights if available_weights > 0 else 0
        final_score += score * adjusted_weight
    
    # Determine performance category
    category = 'Needs Improvement'
    for cat_name, min_score in sorted(CONFIG['performance_categories'].items(), 
                                    key=lambda x: x[1], reverse=True):
        if final_score >= min_score:
            category = cat_name
            break
    
    return final_score, component_scores, category


def generate_roadmap(student_data: Dict[str, Any], performance_category: str) -> Dict[str, Any]:
    """
    Generate personalized career roadmap based on student profile.
    
    Args:
        student_data: Dictionary containing student information
        performance_category: Student's performance category
        
    Returns:
        Dictionary containing detailed roadmap
    """
    area_of_interest = student_data.get('area_of_interest', 'Artificial Intelligence (AI)')
    career_type = student_data.get('career_type', 'Industry')
    
    # Get base template for area of interest
    template = ROADMAP_TEMPLATES.get(area_of_interest, ROADMAP_TEMPLATES['Artificial Intelligence (AI)'])
    
    # Customize based on performance level
    if performance_category == 'High Performer':
        project_level = 'advanced'
        timeline_months = 8
        focus_areas = ['Advanced projects', 'Research opportunities', 'Leadership roles']
    elif performance_category == 'Above Average':
        project_level = 'intermediate'
        timeline_months = 10
        focus_areas = ['Skill deepening', 'Professional networking', 'Industry projects']
    elif performance_category == 'Average':
        project_level = 'intermediate'
        timeline_months = 12
        focus_areas = ['Foundation strengthening', 'Practical experience', 'Certification pursuit']
    else:  # Needs Improvement
        project_level = 'beginner'
        timeline_months = 12
        focus_areas = ['Basic skill building', 'Guided learning', 'Simple projects']
    
    # Generate timeline
    timeline = generate_timeline(template, project_level, timeline_months, performance_category)
    
    # Select appropriate certifications (max 2)
    selected_certs = template['certifications'][:2]
    
    # Customize for career type
    career_specific_advice = get_career_specific_advice(career_type, area_of_interest)
    
    roadmap = {
        'area_of_interest': area_of_interest,
        'performance_category': performance_category,
        'timeline_months': timeline_months,
        'focus_areas': focus_areas,
        'foundational_skills': template['foundational_skills'],
        'recommended_resources': template['resources'],
        'project_suggestions': template['projects'][project_level],
        'recommended_certifications': selected_certs,
        'target_job_titles': template['job_titles'],
        'soft_skills_development': template['soft_skills'],
        'timeline': timeline,
        'career_specific_advice': career_specific_advice
    }
    
    return roadmap


def generate_timeline(template: Dict, project_level: str, months: int, performance_category: str) -> List[Dict]:
    """Generate month-by-month timeline for the roadmap."""
    timeline = []
    
    # Month 1-2: Foundation
    timeline.extend([
        {
            'month': 1,
            'title': 'Foundation Building',
            'tasks': [
                f'Study {template["foundational_skills"][0]}',
                f"Complete introductory course: {template['resources'][0]['name']}",
                'Set up development environment'
            ]
        },
        {
            'month': 2,
            'title': 'Core Skills Development',
            'tasks': [
                f'Learn {template["foundational_skills"][1]}',
                f"Practice with {template['resources'][1]['name']}",
                'Start first project planning'
            ]
        }
    ])
    
    # Month 3-4: First Project
    timeline.extend([
        {
            'month': 3,
            'title': 'First Project Implementation',
            'tasks': [
                f'Begin project: {template["projects"][project_level][0]}',
                'Apply learned concepts practically',
                'Document progress and learnings'
            ]
        },
        {
            'month': 4,
            'title': 'Project Completion & Review',
            'tasks': [
                f'Complete {template["projects"][project_level][0]}',
                'Create project documentation',
                'Seek feedback and iterate'
            ]
        }
    ])
    
    # Month 5-6: Advanced Skills
    timeline.extend([
        {
            'month': 5,
            'title': 'Advanced Skill Development',
            'tasks': [
                f'Study {template["foundational_skills"][2] if len(template["foundational_skills"]) > 2 else "Advanced concepts"}',
                'Join relevant communities and forums',
                'Start certification preparation'
            ]
        },
        {
            'month': 6,
            'title': 'Certification & Networking',
            'tasks': [
                f"Pursue {template['certifications'][0]['name']}",
                'Attend virtual meetups/conferences',
                'Build professional network'
            ]
        }
    ])
    
    # Remaining months: Advanced projects and specialization
    for month in range(7, months + 1):
        if month <= 8:
            timeline.append({
                'month': month,
                'title': 'Advanced Project Development',
                'tasks': [
                    f'Work on {template["projects"][project_level][1] if len(template["projects"][project_level]) > 1 else "Advanced project"}',
                    'Apply for internships/jobs',
                    'Enhance portfolio'
                ]
            })
        elif month <= 10:
            timeline.append({
                'month': month,
                'title': 'Specialization & Portfolio',
                'tasks': [
                    'Specialize in chosen sub-domain',
                    'Complete portfolio projects',
                    'Practice interview skills'
                ]
            })
        else:
            timeline.append({
                'month': month,
                'title': 'Career Preparation',
                'tasks': [
                    'Apply for positions',
                    'Contribute to open source',
                    'Prepare for technical interviews'
                ]
            })
    
    return timeline


def get_career_specific_advice(career_type: str, area_of_interest: str) -> List[str]:
    """Generate career-type specific advice."""
    advice = []
    
    if career_type == 'Industry':
        advice = [
            'Focus on industry-standard tools and technologies',
            'Build projects that solve real business problems',
            'Develop strong communication and teamwork skills',
            'Stay updated with industry trends and best practices'
        ]
    elif career_type == 'Research':
        advice = [
            'Develop strong mathematical and theoretical foundations',
            'Read and understand research papers in your field',
            'Consider pursuing higher education (Masters/PhD)',
            'Contribute to open-source research projects'
        ]
    elif career_type == 'Startups':
        advice = [
            'Learn to work with limited resources and tight deadlines',
            'Develop full-stack capabilities and versatility',
            'Understand business fundamentals and user needs',
            'Build a strong network in the startup ecosystem'
        ]
    elif career_type == 'Freelance':
        advice = [
            'Build a strong personal brand and online presence',
            'Develop excellent client communication skills',
            'Create a diverse portfolio showcasing various skills',
            'Learn business skills: pricing, contracts, and marketing'
        ]
    
    return advice


def generate_ml_roadmap(student_data: Dict[str, Any], career_role: str, performance_level: str) -> Dict[str, Any]:
    """Generate personalized roadmap based on ML career role prediction."""
    
    # Career-specific roadmaps
    career_roadmaps = {
        "Software Developer": {
            "foundational_skills": [
                "Programming Fundamentals (Python, Java, JavaScript)",
                "Data Structures and Algorithms",
                "Object-Oriented Programming",
                "Version Control (Git)",
                "Database Management (SQL, NoSQL)"
            ],
            "advanced_skills": [
                "Framework Proficiency (React, Django, Spring)",
                "API Development and Integration",
                "Cloud Platforms (AWS, Azure, GCP)",
                "DevOps Practices",
                "Testing and Debugging"
            ],
            "resources": [
                {"name": "freeCodeCamp", "url": "https://www.freecodecamp.org/"},
                {"name": "The Odin Project", "url": "https://www.theodinproject.com/"},
                {"name": "Coursera: Full Stack Development", "url": "https://www.coursera.org/professional-certificates/full-stack-development"},
                {"name": "GitHub Learning Lab", "url": "https://lab.github.com/"}
            ]
        },
        "Data Scientist": {
            "foundational_skills": [
                "Python/R Programming",
                "Statistics and Probability",
                "Data Visualization (Matplotlib, Seaborn, Tableau)",
                "SQL and Database Querying",
                "Excel and Spreadsheet Analysis"
            ],
            "advanced_skills": [
                "Machine Learning Algorithms",
                "Deep Learning Frameworks (TensorFlow, PyTorch)",
                "Big Data Technologies (Spark, Hadoop)",
                "Statistical Modeling",
                "Business Intelligence"
            ],
            "resources": [
                {"name": "Kaggle Learn", "url": "https://www.kaggle.com/learn"},
                {"name": "DataCamp", "url": "https://www.datacamp.com/"},
                {"name": "Coursera: Data Science Specialization", "url": "https://www.coursera.org/specializations/jhu-data-science"},
                {"name": "Towards Data Science", "url": "https://towardsdatascience.com/"}
            ]
        },
        "ML Engineer": {
            "foundational_skills": [
                "Advanced Python Programming",
                "Mathematics (Linear Algebra, Calculus)",
                "Machine Learning Fundamentals",
                "Software Engineering Principles",
                "Data Preprocessing and Feature Engineering"
            ],
            "advanced_skills": [
                "Deep Learning and Neural Networks",
                "ML Model Deployment",
                "MLOps Practices",
                "Cloud ML Services",
                "Model Optimization and Scaling"
            ],
            "resources": [
                {"name": "Google ML Crash Course", "url": "https://developers.google.com/machine-learning/crash-course"},
                {"name": "Fast.ai", "url": "https://www.fast.ai/"},
                {"name": "Coursera: Machine Learning Engineering", "url": "https://www.coursera.org/specializations/machine-learning-engineering-for-production-mlops"},
                {"name": "MLflow Documentation", "url": "https://mlflow.org/docs/latest/index.html"}
            ]
        },
        "Cloud Engineer": {
            "foundational_skills": [
                "Networking Fundamentals",
                "Linux/Unix Systems",
                "Scripting (Python, Bash)",
                "Virtualization and Containers",
                "Basic Security Concepts"
            ],
            "advanced_skills": [
                "Cloud Platform Expertise (AWS, Azure, GCP)",
                "Infrastructure as Code (Terraform, CloudFormation)",
                "CI/CD Pipelines",
                "Monitoring and Logging",
                "Cost Optimization"
            ],
            "resources": [
                {"name": "AWS Certified Solutions Architect", "url": "https://aws.amazon.com/certification/certified-solutions-architect-associate/"},
                {"name": "Microsoft Azure Fundamentals", "url": "https://docs.microsoft.com/en-us/learn/paths/azure-fundamentals/"},
                {"name": "Google Cloud Skills Boost", "url": "https://www.cloudskillsboost.google/"},
                {"name": "Terraform Tutorial", "url": "https://learn.hashicorp.com/tutorials/terraform"}
            ]
        },
        "Cybersecurity Specialist": {
            "foundational_skills": [
                "Network Security",
                "Operating Systems Security",
                "Cryptography Basics",
                "Risk Assessment",
                "Security Policies and Compliance"
            ],
            "advanced_skills": [
                "Penetration Testing",
                "Incident Response",
                "Security Information and Event Management (SIEM)",
                "Ethical Hacking",
                "Security Architecture"
            ],
            "resources": [
                {"name": "CompTIA Security+", "url": "https://www.comptia.org/training/resources/exam-objectives/security"},
                {"name": "TryHackMe", "url": "https://tryhackme.com/"},
                {"name": "Hack The Box", "url": "https://www.hackthebox.com/"},
                {"name": "Coursera: Cybersecurity Specialization", "url": "https://www.coursera.org/specializations/cybersecurity"}
            ]
        },
        "Software Tester": {
            "foundational_skills": [
                "Software Testing Fundamentals",
                "Test Planning and Design",
                "Manual Testing Techniques",
                "Bug Tracking and Reporting",
                "Quality Assurance Processes"
            ],
            "advanced_skills": [
                "Automated Testing (Selenium, Cypress)",
                "Performance Testing",
                "API Testing",
                "Mobile Testing",
                "Test Management Tools"
            ],
            "resources": [
                {"name": "ISTQB Foundation Level", "url": "https://www.istqb.org/certification/path-to-foundation-level.html"},
                {"name": "Selenium WebDriver", "url": "https://www.selenium.dev/documentation/"},
                {"name": "Udemy: Software Testing Masterclass", "url": "https://www.udemy.com/course/software-testing/"},
                {"name": "Ministry of Testing", "url": "https://www.ministryoftesting.com/"}
            ]
        },
        "Web Developer": {
            "foundational_skills": [
                "HTML5, CSS3, JavaScript",
                "Responsive Design",
                "Frontend Frameworks (React, Vue, Angular)",
                "Version Control (Git)",
                "Basic Backend Knowledge"
            ],
            "advanced_skills": [
                "Advanced JavaScript/TypeScript",
                "State Management",
                "Web Performance Optimization",
                "Progressive Web Apps (PWA)",
                "Web Security"
            ],
            "resources": [
                {"name": "MDN Web Docs", "url": "https://developer.mozilla.org/"},
                {"name": "Frontend Masters", "url": "https://frontendmasters.com/"},
                {"name": "The Net Ninja", "url": "https://www.thenetninja.co.uk/"},
                {"name": "freeCodeCamp", "url": "https://www.freecodecamp.org/"}
            ]
        },
        "Other": {
            "foundational_skills": [
                "Identify your specific area of interest",
                "Develop strong foundational programming skills",
                "Build a portfolio of projects",
                "Network with professionals in your field",
                "Stay updated with industry trends"
            ],
            "advanced_skills": [
                "Specialize in your chosen domain",
                "Develop business and communication skills",
                "Learn project management",
                "Understand industry-specific tools",
                "Build a personal brand"
            ],
            "resources": [
                {"name": "LinkedIn Learning", "url": "https://www.linkedin.com/learning/"},
                {"name": "Coursera", "url": "https://www.coursera.org/"},
                {"name": "edX", "url": "https://www.edx.org/"},
                {"name": "Udemy", "url": "https://www.udemy.com/"}
            ]
        }
    }
    
    roadmap = career_roadmaps.get(career_role, career_roadmaps["Other"])
    
    # Performance-level specific recommendations
    if performance_level == "High":
        timeline = "6-12 months"
        difficulty = "Advanced"
        focus_areas = [
            "Leadership and team management skills",
            "Advanced specialization in your domain",
            "Mentorship and knowledge sharing",
            "Industry networking and conference participation",
            "Contributing to open-source projects"
        ]
    elif performance_level == "Medium":
        timeline = "12-18 months"
        difficulty = "Intermediate"
        focus_areas = [
            "Strengthen foundational skills",
            "Build more practical projects",
            "Obtain relevant certifications",
            "Seek internship or junior opportunities",
            "Join professional communities"
        ]
    else:  # Low
        timeline = "18-24 months"
        difficulty = "Beginner"
        focus_areas = [
            "Focus on core fundamentals",
            "Start with basic projects",
            "Consider additional coursework or training",
            "Build study habits and discipline",
            "Seek mentorship and guidance"
        ]
    
    return {
        "career_role": career_role,
        "performance_level": performance_level,
        "timeline": timeline,
        "difficulty": difficulty,
        "foundational_skills": roadmap["foundational_skills"],
        "advanced_skills": roadmap["advanced_skills"],
        "resources": roadmap["resources"],
        "focus_areas": focus_areas,
        "next_steps": [
            f"Start with foundational skills: {roadmap['foundational_skills'][0]}",
            f"Create a learning plan for {timeline}",
            f"Build at least 3 projects related to {career_role}",
            f"Connect with professionals in {career_role} field",
            f"Track your progress and adjust as needed"
        ]
    }


def get_demo_profiles() -> List[Dict[str, Any]]:
    """Return sample demo profiles for testing."""
    return [
        {
            'name': 'Alice Johnson',
            'email': 'alice@example.com',
            'cgpa': 9.0,
            'attendance': 92,
            'projects': 4,
            'internships': 2,
            'skills': 'python, pandas, ml, sql, tensorflow',
            'area_of_interest': 'Artificial Intelligence (AI)',
            'certifications': 'AWS ML Specialty, TensorFlow Developer',
            'career_type': 'Industry',
            'soft_skills': 4,
            'extra_curriculars': True,
            # ML model specific fields
            'arrears': 0,
            'hackathons': 3,
            'awards': 2,
            'python_certifications': 2,
            'Data analytics_certifications': 1,
            'ML_certifications': 2,
            'Cloud_certifications': 1,
            'Cybersecurity_certifications': 0,
            'Software Testing_certifications': 0,
            'web_development_certifications': 1
        },
        {
            'name': 'Bob Smith',
            'email': 'bob@example.com',
            'cgpa': 7.0,
            'attendance': 60,
            'projects': 1,
            'internships': 0,
            'skills': 'html, css, javascript',
            'area_of_interest': 'UI/UX',
            'certifications': 0,
            'career_type': 'Freelance',
            'soft_skills': 3,
            'extra_curriculars': False,
            # ML model specific fields
            'arrears': 2,
            'hackathons': 0,
            'awards': 0,
            'python_certifications': 0,
            'Data analytics_certifications': 0,
            'ML_certifications': 0,
            'Cloud_certifications': 0,
            'Cybersecurity_certifications': 0,
            'Software Testing_certifications': 0,
            'web_development_certifications': 1
        },
        {
            'name': 'Charlie Brown',
            'email': 'charlie@example.com',
            'cgpa': 6.0,
            'attendance': 75,
            'projects': 0,
            'internships': 0,
            'skills': 'c, c++, networking',
            'area_of_interest': 'Network Security',
            'certifications': 0,
            'career_type': 'Industry',
            'soft_skills': 2,
            'extra_curriculars': True,
            # ML model specific fields
            'arrears': 4,
            'hackathons': 1,
            'awards': 0,
            'python_certifications': 0,
            'Data analytics_certifications': 0,
            'ML_certifications': 0,
            'Cloud_certifications': 0,
            'Cybersecurity_certifications': 1,
            'Software Testing_certifications': 0,
            'web_development_certifications': 0
        }
    ]


# Database integration placeholder - uncomment and modify as needed
"""
# Optional: Database integration for persistent storage
# Requires SQLite and appropriate Flask extensions

def init_database():
    import sqlite3
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            cgpa REAL,
            attendance REAL,
            projects INTEGER,
            internships INTEGER,
            skills TEXT,
            area_of_interest TEXT,
            certifications TEXT,
            career_type TEXT,
            soft_skills INTEGER,
            extra_curriculars BOOLEAN,
            score REAL,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_student_data(student_data, score, category):
    import sqlite3
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO students (name, email, cgpa, attendance, projects, internships,
                            skills, area_of_interest, certifications, career_type,
                            soft_skills, extra_curriculars, score, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        student_data.get('name'), student_data.get('email'),
        student_data.get('cgpa'), student_data.get('attendance'),
        student_data.get('projects'), student_data.get('internships'),
        student_data.get('skills'), student_data.get('area_of_interest'),
        student_data.get('certifications'), student_data.get('career_type'),
        student_data.get('soft_skills'), student_data.get('extra_curriculars'),
        score, category
    ))
    conn.commit()
    conn.close()
"""
