"""
RAG System Class - للاستخدام في الداشبورد
يدعم رفع ملفات متعددة والتعلم التلقائي
"""
import os
import sys
from pathlib import Path
from typing import List, Dict, Any
import tempfile
import shutil

# Set UTF-8 encoding for console output
if sys.platform == 'win32':
    try:
        import codecs
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    except:
        pass  # إذا فشل، استمر بدون ترميز خاص

from langchain_community.document_loaders import (
    PyPDFLoader, 
    TextLoader, 
    CSVLoader,
    UnstructuredWordDocumentLoader,
    UnstructuredExcelLoader,
    UnstructuredPowerPointLoader
)
import pandas as pd
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

class RAGSystem:
    """
    نظام RAG مرن يدعم:
    - رفع ملفات متعددة
    - أنواع ملفات مختلفة
    - التعلم التلقائي
    - الاستعلام الفوري
    """
    
    def __init__(self, 
                 google_api_key: str = None,
                 vector_store_path: str = "data/vector_store",
                 model_name: str = "gemini-2.5-flash"):
        """
        تهيئة النظام
        
        Args:
            google_api_key: مفتاح Google API
            vector_store_path: مسار قاعدة البيانات
            model_name: اسم نموذج Gemini
        """
        load_dotenv()
        
        self.google_api_key = google_api_key or os.getenv("GOOGLE_API_KEY")
        self.vector_store_path = vector_store_path
        self.model_name = model_name
        
        # إعداد المكونات
        self._setup_embeddings()
        self._setup_llm()
        self._setup_text_splitter()
        self._load_or_create_vectorstore()
        self._setup_rag_chain()
        
        # أنواع الملفات المدعومة
        self.supported_extensions = {
            '.pdf': self._load_pdf,
            '.txt': self._load_text,
            '.csv': self._load_csv,
            '.docx': self._load_docx,
            '.doc': self._load_docx,
            '.xlsx': self._load_excel,
            '.xls': self._load_excel,
            '.pptx': self._load_powerpoint,
            '.ppt': self._load_powerpoint
        }
        
        print("✅ تم تهيئة نظام RAG بنجاح!")
    
    def _setup_embeddings(self):
        """إعداد نموذج التضمين"""
        print("🔢 تهيئة نموذج التضمين...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
    
    def _setup_llm(self):
        """إعداد نموذج اللغة"""
        print("🤖 تهيئة Gemini 2.5 Flash...")
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            google_api_key=self.google_api_key,
            temperature=0.3,  # زيادة الإبداع قليلاً
            max_tokens=2048,  # زيادة طول الإجابة المسموح
            convert_system_message_to_human=True
        )
    
    def _setup_text_splitter(self):
        """إعداد مقسم النصوص"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1500,  # زيادة حجم القطع
            chunk_overlap=300,  # زيادة التداخل
            length_function=len,
            is_separator_regex=False,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]  # فواصل أفضل للعربية
        )
    
    def _load_or_create_vectorstore(self):
        """تحميل أو إنشاء قاعدة البيانات"""
        print("💾 تحميل قاعدة البيانات...")
        
        if os.path.exists(self.vector_store_path):
            # تحميل قاعدة بيانات موجودة
            self.vectorstore = Chroma(
                persist_directory=self.vector_store_path,
                embedding_function=self.embeddings
            )
            print(f"   📂 تم تحميل {self.vectorstore._collection.count()} مستند")
        else:
            # إنشاء قاعدة بيانات جديدة
            self.vectorstore = Chroma(
                persist_directory=self.vector_store_path,
                embedding_function=self.embeddings
            )
            print("   📂 تم إنشاء قاعدة بيانات جديدة")
    
    def _setup_rag_chain(self):
        """إعداد سلسلة RAG"""
        # إعداد القالب
        template = """أنت مساعد ذكي متخصص في الإجابة على الأسئلة بناءً على لائحة المعهد العالي للهندسة والتكنولوجيا بطنطا .

السياق المتوفر: {context}

السؤال: {question}

التعليمات:
1. اقرأ السياق المقدم بعناية
2. استخدم المعلومات الموجودة في السياق للإجابة على السؤال
3. إذا وجدت معلومات ذات صلة، اجمعها وقدم إجابة مفيدة
4. إذا كان السياق يحتوي على معلومات جزئية، استخدمها وأشر إلى ذلك
5. فقط في حالة عدم وجود أي معلومات ذات صلة نهائياً، قل "لا توجد معلومات كافية للإجابة على هذا السؤال"
6. كن مفيداً ومفصلاً في إجابتك
7. استخدم اللغة العربية الفصحى

الإجابة:"""

        self.prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
        
        # إعداد المسترجع مع إعدادات محسنة
        self.retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": 8,  # زيادة عدد المستندات المسترجعة
            }
        )
        
        # إعداد السلسلة
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        self.rag_chain = (
            {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
            | self.prompt
            | self.llm
            | StrOutputParser()
        )
    
    def _load_pdf(self, file_path: str) -> List:
        """تحميل ملف PDF"""
        loader = PyPDFLoader(file_path)
        return loader.load()
    
    def _load_text(self, file_path: str) -> List:
        """تحميل ملف نصي"""
        loader = TextLoader(file_path, encoding='utf-8')
        return loader.load()
    
    def _load_csv(self, file_path: str) -> List:
        """تحميل ملف CSV"""
        loader = CSVLoader(file_path)
        return loader.load()
    
    def _load_docx(self, file_path: str) -> List:
        """تحميل ملف Word"""
        loader = UnstructuredWordDocumentLoader(file_path)
        return loader.load()
    
    def _load_excel(self, file_path: str) -> List:
        """تحميل ملف Excel"""
        try:
            # استخدام UnstructuredExcelLoader
            loader = UnstructuredExcelLoader(file_path)
            return loader.load()
        except Exception as e:
            # طريقة بديلة باستخدام pandas
            print(f"   ⚠️ استخدام طريقة بديلة لـ Excel: {e}")
            try:
                df = pd.read_excel(file_path)
                content = df.to_string()
                
                # إنشاء document object
                from langchain_core.documents import Document
                doc = Document(
                    page_content=content,
                    metadata={"source": file_path}
                )
                return [doc]
            except Exception as e2:
                raise Exception(f"فشل في تحميل ملف Excel: {e2}")
    
    def _load_powerpoint(self, file_path: str) -> List:
        """تحميل ملف PowerPoint"""
        loader = UnstructuredPowerPointLoader(file_path)
        return loader.load()
    
    def add_file(self, file_path: str, file_name: str = None) -> Dict[str, Any]:
        """
        إضافة ملف جديد للنظام
        
        Args:
            file_path: مسار الملف
            file_name: اسم الملف (اختياري)
            
        Returns:
            dict: معلومات عن العملية
        """
        try:
            file_path = Path(file_path)
            file_name = file_name or file_path.name
            extension = file_path.suffix.lower()
            
            print(f"📄 معالجة ملف: {file_name}")
            
            # التحقق من دعم نوع الملف
            if extension not in self.supported_extensions:
                return {
                    "success": False,
                    "error": f"نوع الملف {extension} غير مدعوم",
                    "supported_types": list(self.supported_extensions.keys())
                }
            
            # تحميل الملف
            loader_func = self.supported_extensions[extension]
            documents = loader_func(str(file_path))
            
            # إضافة معلومات إضافية
            for doc in documents:
                doc.metadata['source_file'] = file_name
                doc.metadata['file_type'] = extension[1:]  # إزالة النقطة
                doc.metadata['upload_timestamp'] = str(Path().cwd())
            
            # تقسيم النصوص
            split_docs = self.text_splitter.split_documents(documents)
            
            # إضافة للقاعدة
            self.vectorstore.add_documents(split_docs)
            
            print(f"   ✅ تم إضافة {len(split_docs)} قطعة نصية")
            
            return {
                "success": True,
                "file_name": file_name,
                "file_type": extension,
                "pages_count": len(documents),
                "chunks_count": len(split_docs),
                "total_documents": self.vectorstore._collection.count()
            }
            
        except Exception as e:
            print(f"   ❌ خطأ في معالجة الملف: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_files_batch(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """
        إضافة عدة ملفات دفعة واحدة
        
        Args:
            file_paths: قائمة مسارات الملفات
            
        Returns:
            list: نتائج معالجة كل ملف
        """
        results = []
        
        print(f"📦 معالجة {len(file_paths)} ملف...")
        
        for file_path in file_paths:
            result = self.add_file(file_path)
            results.append(result)
        
        successful = sum(1 for r in results if r["success"])
        print(f"✅ تم معالجة {successful}/{len(file_paths)} ملف بنجاح")
        
        return results
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        طرح سؤال على النظام
        
        Args:
            question: السؤال
            
        Returns:
            dict: الإجابة ومعلومات إضافية
        """
        try:
            print(f"🔍 البحث عن: {question}")
            
            # الحصول على المستندات ذات الصلة
            relevant_docs = self.retriever.invoke(question)
            
            # الحصول على الإجابة
            answer = self.rag_chain.invoke(question)
            
            return {
                "success": True,
                "question": question,
                "answer": answer,
                "sources": [
                    {
                        "file": doc.metadata.get('source_file', 'unknown'),
                        "type": doc.metadata.get('file_type', 'unknown')
                    }
                    for doc in relevant_docs
                ],
                "sources_count": len(relevant_docs)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        الحصول على معلومات النظام
        
        Returns:
            dict: معلومات النظام
        """
        return {
            "total_documents": self.vectorstore._collection.count(),
            "supported_file_types": list(self.supported_extensions.keys()),
            "model_name": self.model_name,
            "vector_store_path": self.vector_store_path
        }
    
    def reload_existing_files(self) -> Dict[str, Any]:
        """
        إعادة تحميل الملفات الموجودة بالإعدادات الجديدة
        
        Returns:
            dict: نتائج إعادة التحميل
        """
        try:
            print("🔄 إعادة تحميل الملفات الموجودة...")
            
            # حذف قاعدة البيانات الحالية
            if os.path.exists(self.vector_store_path):
                import shutil
                shutil.rmtree(self.vector_store_path)
                print("   🗑️ تم حذف قاعدة البيانات القديمة")
            
            # إنشاء قاعدة بيانات جديدة
            self.vectorstore = Chroma(
                persist_directory=self.vector_store_path,
                embedding_function=self.embeddings
            )
            
            # إعادة إعداد المسترجع
            retriever = self.vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={
                    "k": 8,
                }
            )
            
            # البحث عن الملفات الموجودة وإضافتها
            files_to_reload = []
            
            # البحث في مجلد PDF
            pdf_dir = Path("data/pdf")
            if pdf_dir.exists():
                files_to_reload.extend(pdf_dir.glob("*.pdf"))
            
            # البحث في مجلد النصوص
            text_dir = Path("data/text")
            if text_dir.exists():
                files_to_reload.extend(text_dir.glob("*.txt"))
            
            # البحث في مجلد المستندات
            docs_dir = Path("data/documents")
            if docs_dir.exists():
                for ext in [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt", ".csv"]:
                    files_to_reload.extend(docs_dir.glob(f"*{ext}"))
            
            results = []
            for file_path in files_to_reload:
                result = self.add_file(str(file_path))
                results.append(result)
            
            successful = sum(1 for r in results if r["success"])
            
            return {
                "success": True,
                "message": f"تم إعادة تحميل {successful}/{len(files_to_reload)} ملف",
                "files_processed": len(files_to_reload),
                "files_successful": successful,
                "total_documents": self.vectorstore._collection.count()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

# مثال للاستخدام
if __name__ == "__main__":
    # إنشاء النظام
    rag = RAGSystem()
    
    # إضافة ملفات موجودة
    files = [
        "data/pdf/FAQ.pdf",
        "data/pdf/rules.pdf"
    ]
    
    results = rag.add_files_batch(files)
    
    # اختبار الاستعلام
    response = rag.query("ما هي القواعد الموجودة في الملف؟")
    print("\n" + "="*60)
    print("📝 السؤال:", response["question"])
    print("💡 الإجابة:", response["answer"])
    print("📚 المصادر:", response["sources"])
