import streamlit as st
import random
import re

def extract_key_concepts(text):
    """Extract key sentences and concepts from the text."""
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # Extract key terms (words with 5+ characters, capitalized, or frequently occurring)
    words = re.findall(r'\b[A-Z][a-z]+\b|\b[a-z]{5,}\b', text)
    word_freq = {}
    for word in words:
        word_lower = word.lower()
        if word_lower not in ['the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his', 'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use']:
            word_freq[word_lower] = word_freq.get(word_lower, 0) + 1
    
    # Get top key terms
    key_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
    key_terms = [term[0] for term in key_terms]
    
    return sentences, key_terms

def generate_assignments(text, sentences, key_terms):
    """Generate 2 essay-style assignment questions."""
    assignments = []
    
    if len(sentences) >= 2:
        # Assignment 1: Analysis question based on main content
        if key_terms:
            assignments.append(
                f"Write an essay analyzing the role and significance of '{key_terms[0]}' "
                f"as discussed in the provided text. Support your answer with specific examples."
            )
        else:
            assignments.append(
                "Write an essay analyzing the main themes and ideas presented in the text. "
                "Support your answer with specific examples."
            )
        
        # Assignment 2: Critical thinking question
        if len(key_terms) >= 2:
            assignments.append(
                f"Compare and contrast the concepts of '{key_terms[0]}' and '{key_terms[1]}' "
                f"based on the information provided. Discuss their relationship and implications."
            )
        else:
            assignments.append(
                "Critically evaluate the main arguments presented in the text. "
                "Discuss potential limitations or alternative perspectives."
            )
    else:
        # Fallback for short text
        assignments.append(
            "Write an essay discussing the main ideas presented in the provided topic. "
            "Include relevant examples and your analysis."
        )
        assignments.append(
            "Explain the significance and real-world applications of the concepts discussed. "
            "Provide specific examples to support your argument."
        )
    
    return assignments

def generate_quiz_questions(text, sentences, key_terms):
    """Generate 3 multiple-choice quiz questions."""
    questions = []
    
    # Ensure we have enough content
    if len(sentences) < 2:
        sentences = [text[:100], text[100:200], text[200:300]] if len(text) > 200 else [text] * 3
    
    # Question 1: Direct comprehension
    if sentences:
        base_sentence = sentences[0][:80]
        question1 = {
            "question": f"According to the text, which statement best describes the main idea?",
            "options": [
                base_sentence + "...",
                "This concept is completely unrelated to the topic.",
                "The text does not provide any specific information.",
                "This is a contradictory statement to the main idea."
            ],
            "answer": 0
        }
        random.shuffle(question1["options"])
        question1["answer"] = question1["options"].index(base_sentence + "...")
        questions.append(question1)
    
    # Question 2: Key term identification
    if key_terms:
        correct_term = key_terms[0]
        wrong_terms = ["Irrelevant concept", "Unrelated topic", "Contradictory idea"]
        
        question2 = {
            "question": f"Which of the following is a key concept discussed in the text?",
            "options": [correct_term.capitalize()] + wrong_terms,
            "answer": 0
        }
        random.shuffle(question2["options"])
        question2["answer"] = question2["options"].index(correct_term.capitalize())
        questions.append(question2)
    
    # Question 3: Application/inference
    if len(sentences) >= 2:
        question3 = {
            "question": "Based on the information provided, what can be inferred about the topic?",
            "options": [
                "The topic has multiple aspects that are interconnected.",
                "The topic is simple and has no complexity.",
                "The text provides no useful information.",
                "The topic is entirely theoretical with no practical value."
            ],
            "answer": 0
        }
        random.shuffle(question3["options"])
        question3["answer"] = question3["options"].index("The topic has multiple aspects that are interconnected.")
        questions.append(question3)
    
    # Ensure we always have 3 questions
    while len(questions) < 3:
        fallback_question = {
            "question": f"What is the primary focus of the provided text?",
            "options": [
                "Explaining and discussing the main topic in detail",
                "Providing unrelated information",
                "Contradicting established facts",
                "Offering no meaningful content"
            ],
            "answer": 0
        }
        questions.append(fallback_question)
    
    return questions[:3]

# Streamlit UI
st.set_page_config(page_title="Assignment & Quiz Generator", page_icon="📝", layout="wide")

st.title("📝 Assignment & Quiz Generator")
st.markdown("Generate assignments and quiz questions from any document or topic!")

# Input section
st.header("Input Your Content")
input_method = st.radio("Choose input method:", ["Enter Text", "Provide Topic"])

if input_method == "Enter Text":
    input_text = st.text_area(
        "Paste your document or text here:",
        height=200,
        placeholder="Enter the document text here..."
    )
else:
    topic = st.text_input("Enter a topic:", placeholder="e.g., Photosynthesis, World War II, Machine Learning")
    input_text = topic

# Generate button
if st.button("🎯 Generate Assignments & Quiz", type="primary"):
    if input_text and len(input_text.strip()) > 20:
        with st.spinner("Generating questions..."):
            # Extract key information
            sentences, key_terms = extract_key_concepts(input_text)
            
            # Generate assignments
            assignments = generate_assignments(input_text, sentences, key_terms)
            
            # Generate quiz questions
            quiz_questions = generate_quiz_questions(input_text, sentences, key_terms)
            
            # Display results
            st.success("✅ Generation Complete!")
            
            # Assignments section
            st.header("📚 Assignment Questions")
            for i, assignment in enumerate(assignments, 1):
                with st.container():
                    st.subheader(f"Assignment {i}")
                    st.info(assignment)
                    st.markdown("---")
            
            # Quiz section
            st.header("❓ Quiz Questions (Multiple Choice)")
            for i, q in enumerate(quiz_questions, 1):
                with st.container():
                    st.subheader(f"Question {i}")
                    st.write(f"**{q['question']}**")
                    
                    for j, option in enumerate(q['options']):
                        st.write(f"{chr(65+j)}. {option}")
                    
                    with st.expander("Show Answer"):
                        st.success(f"**Correct Answer: {chr(65+q['answer'])}. {q['options'][q['answer']]}**")
                    
                    st.markdown("---")
    else:
        st.error("⚠️ Please provide at least 20 characters of text or a valid topic.")

# Sidebar with instructions
with st.sidebar:
    st.header("ℹ️ How to Use")
    st.markdown("""
    1. **Choose Input Method**: Select whether you want to paste text or provide a topic
    2. **Enter Content**: Provide your document text or topic
    3. **Generate**: Click the generate button
    4. **Review**: Review your assignments and quiz questions
    
    **Tips:**
    - Longer texts generate better questions
    - Include key terms and concepts
    - Text should be at least 20 characters
    """)
    
    st.header("📊 Output")
    st.markdown("""
    - **2 Assignment Questions**: Essay-style prompts
    - **3 Quiz Questions**: Multiple choice with answers
    """)
    
    st.markdown("---")
    st.markdown("Made with ❤️ using Streamlit")