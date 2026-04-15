from django.shortcuts import render, redirect
from .models import *
import json
from django.http import JsonResponse, HttpResponse
import os
import google.generativeai as genai
from dotenv import load_dotenv
from django.db import connection

# Load from .env
load_dotenv()

def dashboard(request):
    if request.method == "POST":
        data = request.POST
        name = data.get('name')
        number = data.get('number')
        email = data.get('email')
        department = data.get('department')

        EMP.objects.create(name=name, number=number, email=email, department=department)
        return redirect("/dashboard")

    data = EMP.objects.all()
    context = {
        'emp_dict': data
    }
    return render(request, "emp/dashboard.html", context)


def update(request):
    id = request.GET.get('id')
    emp_data = EMP.objects.filter(id=id).first()
    context = {
        'emp' : emp_data
    }
    if request.method == "POST":
        data = request.POST
        name = data.get('name')
        number = data.get('number')
        email = data.get('email')
        department = data.get('department')

        EMP.objects.filter(id=id).update(
            name=name, number=number, email=email, department=department
        )
        return redirect("/dashboard")
    return render(request, "emp/update.html", context)

def delete(request):
    id = request.GET.get('id')
    EMP.objects.filter(id=id).delete()
    return redirect("/dashboard")




# For Chatbot

SCHEMA_CONTEXT = """
You are a SQL expert. The database table is named 'emp_emp'.
Columns are:
- id (Integer, Primary Key)
- name (String)
- number (BigInt)
- email (String)
- department (String)

Rules:
1. If the user wants to see or count data, use SELECT.
2. If the user wants to add data, use INSERT.
3. If the user wants to change data, use UPDATE.
4. If the user wants to remove data, use DELETE.
5. If the user is just chatting or asking a general question, do NOT return SQL. Just respond normally.
6. Return ONLY the raw SQL query. No markdown, no backticks, no '```sql'.
"""

# Getting API KEY from .env
API_KEY = os.getenv('API_KEY')

# configuring genai with API KEY
try:
    genai.configure(api_key=API_KEY)
except:
    HttpResponse("Error! The GEMINI_API_KEY was not found.", status=404)
model = genai.GenerativeModel('gemini-2.5-flash')

def chat_with_gemini(request):
    if request.method == "POST":

        data = json.loads(request.body)
        user_input = data.get('message', '')

        # Session Handling
        # Getting history of chats
        chat_history = request.session.get('chat_history',[])

        # Start/Resume chat with history
        chat = model.start_chat(history=chat_history)

        # Re-save chat history
        # request.session.get('chat_history') = chat.history


        # Phase 1 : Generate SQL
        PROMPT = f"{SCHEMA_CONTEXT}\n\nUser Question : {user_input}"
        response = model.generate_content(PROMPT)
        raw_response = response.text.strip()

        # Phase 2 : Query Cleaning
        # cleaning out common markdown artifacts
        clean_query = raw_response.replace("```sql", "").replace("```", "").strip()
        print(clean_query)

        # Check what it returns SQL Query or plain text.
        sql_keywords = ('SELECT', 'INSERT', 'UPDATE', 'DELETE')
        if clean_query.upper().startswith(sql_keywords):
            
            # Phase 3 : Execution
            try:
                with connection.cursor() as coursor:
                    coursor.execute(clean_query)

                    # Handel if query is SELECT
                    if clean_query.upper().startswith('SELECT'):
                        # print("select query")
                        columns = [col[0] for col in coursor.description]
                        rows = coursor.fetchall()

                        # Combine columns and rows into a readable format for Gemini
                        data_for_gemini = [dict(zip(columns, row)) for row in rows]
                        final_reply = f"Database Results: {data_for_gemini}"

                    # Handel if query is INSERT, UPDATE, DELETE
                    else:
                        # print("non select query")
                        final_reply = "Successfully executed ! Database Updated"

                    # Send database result back to gemini for Humanize
                    human_prompt = f"""
                        User Query: '{user_input}'
                        Database Output: '{final_reply}'
                        
                        Instructions:
                        1. If the Database Output contains actual data records, format them into a clean HTML table.
                        2. If the Database Output says 'Successfully executed' or 'Database Updated', do NOT say 'No records found'. 
                        Instead, give a friendly confirmation of the action (e.g., "Done! I've added Azim to the team.").
                        3. Only say 'No records found' if a SELECT query returned 0 results.
                        4. Keep it very brief for the chat window.
                    """
                    human_response = model.generate_content(human_prompt)
                    # cleaning out common markdown artifacts
                    clean_reply = human_response.text.replace("```html", "").replace("```", "").strip()
                    return JsonResponse({"reply" : clean_reply})

            except Exception as error:
                return HttpResponse(f"{error}", status=404)
        
        # Returning descriptive answer
        else:
            return JsonResponse({"reply" : raw_response})
    
    else:
        return HttpResponse("Only POST method is allowed!!!", status=404)