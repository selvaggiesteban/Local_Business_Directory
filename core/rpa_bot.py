import sys
import os
import sqlite3
import re
import json
import asyncio
from pathlib import Path
import google.generativeai as genai
from core.config import DB_PATH, GEMINI_API_KEY

class BaseBot:
    def __init__(self, prompt_template):
        self.prompt_template = prompt_template
        if not GEMINI_API_KEY:
            print("⚠️ GEMINI_API_KEY no encontrada en variables de entorno.")
        else:
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')
        
    async def analyze_content(self, context_list):
        if not hasattr(self, 'model'):
            return None
        try:
            context = "\n".join(context_list)
            response = await asyncio.to_thread(
                self.model.generate_content, 
                self.prompt_template.format(contexto=context)
            )
            clean_json = re.search(r'\{.*\}', response.text, re.DOTALL)
            if clean_json:
                return json.loads(clean_json.group(0))
        except Exception as e:
            print(f"Error Gemini ({self.__class__.__name__}): {e}")
        return None

    def execute_query(self, query, params=(), commit=True):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(query, params)
            if commit:
                conn.commit()
            result = cursor.fetchall()
            conn.close()
            return result
        except Exception as e:
            print(f"Error DB ({self.__class__.__name__}): {e}")
            return None

    def update_lead(self, identifier, data, channel_name):
        # Lógica genérica de actualización/inserción de lead
        # Intenta buscar el lead por identificador (email o mención en metadatos)
        search_query = "SELECT primary_email FROM main WHERE other_emails LIKE ? OR linkedin LIKE ?"
        rows = self.execute_query(search_query, (f"%{identifier}%", f"%{identifier}%"), commit=False)
        
        if rows:
            email = rows[0][0]
            update_query = f"""
                UPDATE main SET 
                    title = ?, 
                    {channel_name.lower()}_proc = 1,
                    campaigns = campaigns || ?,
                    last_interaction = CURRENT_TIMESTAMP
                WHERE primary_email = ?
            """
            self.execute_query(update_query, (data['nombre'], f', {channel_name} RPA', email))
            print(f"✅ DB Actualizada ({channel_name}): {data['nombre']} ({identifier})")
        else:
            insert_query = f"""
                INSERT INTO main (title, {channel_name.lower()}_proc, campaigns, deliverability, other_emails, date_added)
                VALUES (?, 1, ?, 'falta primer envío SMTP', ?, CURRENT_TIMESTAMP)
            """
            self.execute_query(insert_query, (data['nombre'], f'{channel_name} RPA', f"{channel_name}: {identifier}"))
            print(f"✨ Nuevo Lead Inyectado ({channel_name}): {data['nombre']} ({identifier})")
