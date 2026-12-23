import os
import uuid
from fastapi import FastAPI,Request,Form
from fastapi.responses import HTMLResponse,FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi .templating import Jinja2Templates
from services.evaluator import evaluate_essay,generate_feedback_docx


app =FastAPI(title="BandForge")

os.makedirs("static",exist_ok=True)
os.makedirs("temp",exist_ok=True)

app.mount("/static",StaticFiles(directory="static")),
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class="HTMLREsponse")
async def home(request:Request):
   return templates.TemplateResponse("index.html",{"request:request"})    

@app.post("/api/evaluate")
async def analyze_writing(
    task_type:str=Form(...),
    prompt_topic:str=Form(...),
    essay_text:str = Form(...),
): 
     
   try: 
      result = evaluate_essay(task_type,prompt_topic,essay_text)
      report_id = str(uuid.uuid4())[:8]
      filename=f"BandForge_Report_{report_id}.docx"
      filepath=os.path.join("temp",filename)
      generate_feedback_docx(result,task_type,prompt_topic,filepath)
      result["download_url"]=f"/download/{filename}"
      return JSONResponse(content=result)
   except Exception as e:
            return JSONResponse(status_code=500,content={"error":str(e)})  


@app.get("/download/{filename}")
async def download_report(filename:str):
    filepath=os.path.join("temp",filename)
    if os.path.exists(filepath):
     return FileResponse(
        path=filepath,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
     )
    return JSONResponse(status_code=404, content={"error": "File not found"})


















































































































































































