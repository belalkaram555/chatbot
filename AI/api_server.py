"""
FastAPI Server للتكامل مع Laravel Backend
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tempfile
import os
import sys
from typing import List, Dict, Any

# Set UTF-8 encoding for console output
if sys.platform == 'win32':
    try:
        import codecs
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    except:
        pass

from rag_system import RAGSystem

# إنشاء FastAPI app
app = FastAPI(
    title="RAG System API",
    description="نظام RAG للتكامل مع Laravel Backend",
    version="1.0.0"
)

# إعداد CORS للسماح لـ Laravel بالوصول
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # في الإنتاج، حدد domains محددة
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تهيئة النظام
print("🚀 تهيئة RAG System...")
try:
    rag_system = RAGSystem()
    print("✅ تم تهيئة النظام بنجاح!")
except Exception as e:
    print(f"❌ خطأ في تهيئة النظام: {e}")
    rag_system = None

# Pydantic models
class QuestionRequest(BaseModel):
    question: str

class UploadResponse(BaseModel):
    success: bool
    message: str
    data: Dict[str, Any] = None
    error: str = None

class QueryResponse(BaseModel):
    success: bool
    question: str = None
    answer: str = None
    sources: List[Dict[str, str]] = None
    sources_count: int = None
    error: str = None

@app.get("/")
async def root():
    """الصفحة الرئيسية"""
    return {
        "message": "RAG System API",
        "status": "running",
        "endpoints": {
            "upload": "/upload - POST - رفع ملف",
            "upload-multiple": "/upload-multiple - POST - رفع عدة ملفات",
            "ask": "/ask - POST - طرح سؤال", 
            "stats": "/stats - GET - إحصائيات النظام",
            "health": "/health - GET - فحص حالة النظام",
            "reload-data": "/reload-data - POST - إعادة تحميل البيانات بإعدادات محسنة"
        }
    }

@app.get("/health")
async def health_check():
    """فحص حالة النظام"""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    try:
        stats = rag_system.get_system_info()
        return {
            "status": "healthy",
            "system_info": stats
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"خطأ في النظام: {str(e)}")

@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """رفع ملف جديد للنظام"""
    
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    try:
        print(f"📤 رفع ملف: {file.filename}")
        
        # التحقق من نوع الملف
        file_extension = os.path.splitext(file.filename)[1].lower()
        supported_types = ['.pdf', '.txt', '.csv', '.docx', '.doc', '.xlsx', '.xls', '.pptx', '.ppt']
        
        if file_extension not in supported_types:
            return UploadResponse(
                success=False,
                message="نوع الملف غير مدعوم",
                error=f"الأنواع المدعومة: {', '.join(supported_types)}"
            )
        
        # حفظ الملف مؤقتاً
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        # إضافة الملف للنظام
        result = rag_system.add_file(temp_path, file.filename)
        
        # حذف الملف المؤقت
        os.unlink(temp_path)
        
        if result["success"]:
            return UploadResponse(
                success=True,
                message="تم رفع الملف بنجاح",
                data=result
            )
        else:
            return UploadResponse(
                success=False,
                message="فشل في رفع الملف",
                error=result.get("error", "خطأ غير معروف")
            )
            
    except Exception as e:
        print(f"❌ خطأ في رفع الملف: {e}")
        raise HTTPException(status_code=500, detail=f"خطأ في رفع الملف: {str(e)}")

@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QuestionRequest):
    """طرح سؤال على النظام"""
    
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    try:
        print(f"❓ سؤال: {request.question}")
        
        result = rag_system.query(request.question)
        
        if result["success"]:
            return QueryResponse(
                success=True,
                question=result["question"],
                answer=result["answer"],
                sources=result["sources"],
                sources_count=result["sources_count"]
            )
        else:
            return QueryResponse(
                success=False,
                error=result.get("error", "خطأ في الاستعلام")
            )
            
    except Exception as e:
        print(f"❌ خطأ في الاستعلام: {e}")
        raise HTTPException(status_code=500, detail=f"خطأ في الاستعلام: {str(e)}")

@app.get("/stats")
async def get_stats():
    """الحصول على إحصائيات النظام"""
    
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    try:
        stats = rag_system.get_system_info()
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        print(f"❌ خطأ في الحصول على الإحصائيات: {e}")
        raise HTTPException(status_code=500, detail=f"خطأ في الحصول على الإحصائيات: {str(e)}")

@app.post("/upload-multiple")
async def upload_multiple_files(files: List[UploadFile] = File(...)):
    """رفع عدة ملفات دفعة واحدة"""
    
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    results = []
    
    for file in files:
        try:
            # حفظ الملف مؤقتاً
            file_extension = os.path.splitext(file.filename)[1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_path = temp_file.name
            
            # إضافة الملف للنظام
            result = rag_system.add_file(temp_path, file.filename)
            result["filename"] = file.filename
            results.append(result)
            
            # حذف الملف المؤقت
            os.unlink(temp_path)
            
        except Exception as e:
            results.append({
                "success": False,
                "filename": file.filename,
                "error": str(e)
            })
    
    successful = sum(1 for r in results if r.get("success", False))
    
    return {
        "success": True,
        "message": f"تم معالجة {successful}/{len(files)} ملف بنجاح",
        "results": results
    }

@app.post("/reload-data")
async def reload_existing_data():
    """إعادة تحميل البيانات الموجودة بالإعدادات المحسنة"""
    
    if rag_system is None:
        raise HTTPException(status_code=503, detail="النظام غير متاح")
    
    try:
        print("🔄 بدء إعادة تحميل البيانات...")
        result = rag_system.reload_existing_files()
        
        if result["success"]:
            return {
                "success": True,
                "message": "تم إعادة تحميل البيانات بنجاح",
                "data": result
            }
        else:
            return {
                "success": False,
                "message": "فشل في إعادة تحميل البيانات",
                "error": result.get("error", "خطأ غير معروف")
            }
            
    except Exception as e:
        print(f"❌ خطأ في إعادة التحميل: {e}")
        raise HTTPException(status_code=500, detail=f"خطأ في إعادة التحميل: {str(e)}")

# تشغيل الخادم
if __name__ == "__main__":
    import uvicorn
    import signal
    import sys
    
    def signal_handler(sig, frame):
        print('\n🛑 تم إيقاف السيرفر بواسطة المستخدم')
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Get port from environment variable (Heroku) or use default
    port = int(os.environ.get("PORT", 8082))
    host = os.environ.get("HOST", "0.0.0.0")
    
    print("="*60)
    print("🚀 بدء تشغيل RAG API Server")
    print(f"📡 العنوان: http://{host}:{port}")
    print(f"📚 الوثائق: http://{host}:{port}/docs")
    print("💡 للإيقاف: اضغط Ctrl+C")
    print("="*60)
    
    try:
        uvicorn.run(
            app,  # استخدام app مباشرة بدلاً من string
            host=host, 
            port=port,
            reload=False,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف السيرفر")
    except Exception as e:
        print(f"❌ خطأ في تشغيل السيرفر: {e}")
        sys.exit(1)
