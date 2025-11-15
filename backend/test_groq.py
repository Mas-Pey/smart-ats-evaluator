import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

def run_test():
    load_dotenv()
    
    groq_key = os.environ.get("GROQ_API_KEY")
    
    if not groq_key:
        print("No api key right now")
        return
    
    llm =  ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        max_tokens=None,
        reasoning_format="parsed",
        timeout=None,
        max_retries=2,
    )
    
    messages = [
        (
            "system",
            "Jawab pertanyaan pengguna dengan bahasa gaul dan mudah dipahami. JAWAB SESINGKAT-SINGKATNYA",
        ),
        (
            "human", 
            "Bayangkan anda seorang Senior Back End Develoer kemudian ada client yang tidak tahu tentang programming sama sekali dan bertanya 'Kenapa lebih pilih PostgreSQL daripada MySQL?' "
        ),
    ]
    ai_msg = llm.invoke(messages)
    print(ai_msg.content)
    
if __name__ == "__main__":
    run_test()