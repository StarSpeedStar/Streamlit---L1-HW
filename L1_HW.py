from genai import generate_response
import re
import streamlit as st
def looks_incomplete(text: str) -> bool:
    if not text or len(text.strip()) < 10:
        return True
    t = text.strip()
    if t.endswith(("**", "*", "-", ":", ",", "(", "[", "{")):
        return True
    if re.search(r"\d+\.\s*\*\*$", t):
        return True
    if not re.search(r"[.!?]\s*$", t):
        return True
    return False
def complete_answer(question: str, max_rounds: int = 2) -> str:
    base_prompt = (
        "Answer in clearly numbered points. "
        "Do not cut sentences. Finish each point fully.\n\n"
        f"Question: {question}"
    )
    ans = generate_response(base_prompt, temperature=0.3, max_token=1024)
    rounds = 0
    while rounds < max_rounds and looks_incomplete(ans):
        cont_prompt = (
            "Continue EXACTLY from where you stopped. "
            "Do NOT repeat earlier text. "
            "Finish the incomplete point and complete the answer.\n\n"
            f"Question: {question}\n\n"
            f"Answer so far:\n{ans}\n\nContinue:"
        )
        more = generate_response(cont_prompt, temperature=0.3, max_token=1024)
        if not more or more.strip() in ans:
            break
        ans = (ans.rstrip() + "\n" + more.lstrip()).strip()
        rounds += 1
    return ans
def main():
    st.title("AI Teaching Assistant")
    st.write(
        "Welcome! You can ask me anything about various subjects, and I'll provide an answer."
    )
    if "history" not in st.session_state:
        st.session_state.history = []
    role = st.selectbox(
        "Select AI Role",
        ["Teacher", "Expert", "Friendly Helper"]
    )
    user_input = st.text_input("Enter your question here:")
    if st.button("Clear Conversation"):
        st.session_state.history = []
        st.success("Conversation cleared!")
    if user_input:
        prompt = (
            f"You are a {role}. "
            f"Please answer the following question: {user_input}"
        )
        response = complete_answer(prompt)

        st.session_state.history.append(
            {
                "question": user_input,
                "answer": response
            }
        )
    if st.session_state.history:
        st.subheader("Conversation History")
        for chat in st.session_state.history:
            st.markdown(f"**User:** {chat['question']}")
            st.markdown(f"**AI:** {chat['answer']}")
            st.markdown("---")
    else:
        st.info("Please enter a question to ask.")
if __name__ == "__main__":
    main()