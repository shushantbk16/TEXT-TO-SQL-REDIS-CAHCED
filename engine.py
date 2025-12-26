import sqlite3
import os 
from openai import OpenAI
import redis 


CLIENT =OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="CREATE YOUR OWN API KEY BRO"
)
MODEL_NAME="llama-3.3-70b-versatile"
DB_NAME="sales_data.db"

try:
    redis_client=redis.Redis(host="localhost",port=6379,db=0,, decode_responses=True)
    redis_client.ping()
except Exception as e:
    redis_client = None
    print(f"Error connecting to Redis: {e}")

def get_schema():
    conn=sqlite3.connect(DB_NAME)
    cursor=conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()


    schema_str=""
    for table in tables:
        schema_str+=table[0]+"\n"
    conn.close()
    return schema_str

def text_to_sql(user_question,schema_context):
    cache_key = f"sql_query:{user_question.strip().lower()}"
    if redis_client:
        cached_sql=redis_client.get(cache_key)
        if cached_sql:
            return cached_sql

    system_prompt=f"""
    You are an expert Data Scientist. Your goal is to convert natural language questions into valid SQL queries for a SQLite database.
    
    Here is the Schema of the database you are working with:
    {schema_context}
    
    CRITICAL RULES:
    1. Return ONLY the SQL code. No text, no markdown, no 'Here is the query'.
    2. Use standard SQLite syntax.
    3. If the question involves 'Revenue' or 'Total Sales', you must JOIN the Tables (Products and Sales) and multiply Quantity * Price.
    """

    response=CLIENT.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":user_question}
        ],temperature=0 
    )
    
    sql=response.choices[0].message.content
    sql=sql.replace("```sql", "").replace("```", "").strip()
    if redis_client:
        redis_client.set(cache_key,3600,sql)
    return sql


def run_query(sql_query):

    conn=sqlite3.connect(DB_NAME)
    cursor=conn.cursor()
    results=""
    try:
        cursor.execute(sql_query)
        results=cursor.fetchall()
        conn.close()
        return results
    except Exception as e:
        print(f"Error executing query: {e}")
        results=f"Error: {str(e)}"
    if "Error" in str(results):
        response=CLIENT.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role":"system","content":sql_query},
            {"role":"user","content":f"That SQL query failed with this error: {results}. Please fix the SQL and return ONLY the corrected SQL."}
        ],temperature=0)
        results=response.choices[0].message.content
        results=results.replace("```sql", "").replace("```,", "").strip()

    return results



if __name__=="__main__":
    schema=get_schema()
    print(schema) 

    question = "What is the total revenue from Electronics?"
    print(f"\n--- 2. User Question: {question} ---")
    
    # Step 3: Generate SQL
    print("--- 3. Thinking (LLM)... ---")
    generated_sql = text_to_sql(question, schema)
    print(f"Generated SQL: \n{generated_sql}")

    print("\n--- 4. Execution Result ---")
    answer = run_query(generated_sql)
    print(f"Final Answer: {answer}")