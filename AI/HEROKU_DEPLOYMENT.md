# دليل رفع سيرفر RAG على Heroku

## 📋 المتطلبات الأساسية

1. **حساب Heroku مجاني أو مدفوع**
   - سجل على: https://signup.heroku.com/

2. **تثبيت Heroku CLI**
   - حمل من: https://devcenter.heroku.com/articles/heroku-cli
   - للتحقق من التثبيت: `heroku --version`

3. **Git مثبت على جهازك**
   - للتحقق: `git --version`

---

## 🚀 خطوات الرفع على Heroku

### 1️⃣ تسجيل الدخول إلى Heroku

```bash
heroku login
```

سيفتح متصفح لتسجيل الدخول. أدخل بيانات حسابك.

---

### 2️⃣ إنشاء Git Repository (إذا لم يكن موجود)

انتقل إلى مجلد AI:

```bash
cd d:\projects\laravel\ChatbotProject\AI
```

ثم قم بتهيئة Git:

```bash
git init
git add .
git commit -m "Initial commit for RAG API Server"
```

---

### 3️⃣ إنشاء تطبيق Heroku جديد

```bash
heroku create your-rag-api-name
```

**ملاحظة:** استبدل `your-rag-api-name` باسم فريد لتطبيقك (مثل: `thiet-rag-api`)

أو يمكنك ترك Heroku يختار اسم عشوائي:

```bash
heroku create
```

---

### 4️⃣ إضافة متغيرات البيئة (Environment Variables)

يجب إضافة Google API Key:

```bash
heroku config:set GOOGLE_API_KEY="AIzaSyCGpooM1gbD5zVdA6OiV8dtDsRSRnRX6kQ"
```

إذا كنت تستخدم GROQ أيضاً:

```bash
heroku config:set GROQ_API_KEY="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"
```

للتحقق من المتغيرات:

```bash
heroku config
```

---

### 5️⃣ رفع الكود إلى Heroku

```bash
git push heroku main
```

أو إذا كنت على branch master:

```bash
git push heroku master
```

---

### 6️⃣ التحقق من حالة التطبيق

```bash
heroku ps
```

لعرض اللوجز:

```bash
heroku logs --tail
```

---

### 7️⃣ فتح التطبيق

```bash
heroku open
```

أو اذهب إلى:
```
https://your-rag-api-name.herokuapp.com
```

---

## 🔧 الملفات المهمة التي تم إنشاؤها

### 1. `Procfile`
يحدد كيفية تشغيل التطبيق على Heroku:
```
web: uvicorn api_server:app --host=0.0.0.0 --port=${PORT:-8082}
```

### 2. `runtime.txt`
يحدد إصدار Python:
```
python-3.11.9
```

### 3. `requirements.txt`
يحتوي على جميع المكتبات المطلوبة مع إصداراتها المحددة

### 4. `.gitignore`
يمنع رفع الملفات غير الضرورية (مثل .venv، __pycache__)

---

## 📡 استخدام API بعد الرفع

### الرابط الأساسي:
```
https://your-rag-api-name.herokuapp.com
```

### الوثائق التفاعلية:
```
https://your-rag-api-name.herokuapp.com/docs
```

### Endpoints المتاحة:

1. **Health Check**
   ```
   GET https://your-rag-api-name.herokuapp.com/health
   ```

2. **رفع ملف**
   ```
   POST https://your-rag-api-name.herokuapp.com/upload
   ```

3. **طرح سؤال**
   ```
   POST https://your-rag-api-name.herokuapp.com/ask
   Body: {"question": "سؤالك هنا"}
   ```

4. **الإحصائيات**
   ```
   GET https://your-rag-api-name.herokuapp.com/stats
   ```

---

## 🔄 تحديث التطبيق

عند إجراء تعديلات على الكود:

```bash
git add .
git commit -m "وصف التعديلات"
git push heroku main
```

---

## 🔗 ربط Laravel Backend مع Heroku

في ملف `.env` الخاص بـ Laravel، قم بتحديث:

```env
RAG_API_URL=https://your-rag-api-name.herokuapp.com
```

وفي `config/services.php`:

```php
'rag' => [
    'base_url' => env('RAG_API_URL', 'http://localhost:8082'),
    'timeout' => 120,
],
```

---

## ⚠️ ملاحظات مهمة

### 1. **حجم التخزين المؤقت**
Heroku يوفر نظام ملفات مؤقت (ephemeral filesystem). البيانات المرفوعة ستُحذف عند إعادة تشغيل التطبيق.

**الحل:** استخدم خدمة تخزين خارجية مثل:
- AWS S3
- Google Cloud Storage
- Cloudinary

### 2. **قاعدة بيانات ChromaDB**
ChromaDB تحتاج إلى تخزين دائم. يمكنك:
- استخدام Heroku Postgres مع pgvector
- استخدام خدمة vector database خارجية مثل Pinecone أو Weaviate

### 3. **الذاكرة (RAM)**
- الخطة المجانية: 512MB RAM
- قد تحتاج لخطة مدفوعة للملفات الكبيرة

### 4. **Timeout**
- الخطة المجانية: 30 ثانية timeout للطلبات
- قد تحتاج لتحسين الأداء أو استخدام خطة مدفوعة

---

## 🛠️ حل المشاكل الشائعة

### المشكلة: التطبيق لا يعمل بعد الرفع

**الحل:**
```bash
heroku logs --tail
```
افحص الأخطاء في اللوجز

---

### المشكلة: خطأ في تثبيت المكتبات

**الحل:**
تأكد من أن `requirements.txt` يحتوي على إصدارات محددة ومتوافقة

---

### المشكلة: Port binding error

**الحل:**
تأكد من أن `api_server.py` يستخدم:
```python
port = int(os.environ.get("PORT", 8082))
host = "0.0.0.0"
```

---

### المشكلة: ChromaDB لا يحفظ البيانات

**الحل:**
استخدم خدمة vector database خارجية أو قم بتعديل الكود ليستخدم Heroku Postgres

---

## 📊 مراقبة الأداء

### عرض معلومات التطبيق:
```bash
heroku info
```

### عرض استهلاك الموارد:
```bash
heroku ps
```

### عرض الـ Dynos:
```bash
heroku ps:scale
```

---

## 💰 الخطط والأسعار

### Free Tier (مجاني)
- 512MB RAM
- ينام بعد 30 دقيقة من عدم الاستخدام
- 550 ساعة شهرياً

### Hobby ($7/شهر)
- 512MB RAM
- لا ينام
- ساعات غير محدودة

### Standard ($25-$50/شهر)
- 1-2GB RAM
- أداء أفضل
- مناسب للإنتاج

---

## 🔐 الأمان

### 1. لا تضع API Keys في الكود
استخدم دائماً:
```bash
heroku config:set API_KEY="your-key"
```

### 2. استخدم HTTPS
Heroku يوفر HTTPS تلقائياً

### 3. قيد CORS
في `api_server.py`، غير:
```python
allow_origins=["*"]  # خطر!
```

إلى:
```python
allow_origins=["https://your-frontend-domain.com"]
```

---

## 📚 موارد إضافية

- [Heroku Python Documentation](https://devcenter.heroku.com/categories/python-support)
- [Heroku CLI Commands](https://devcenter.heroku.com/articles/heroku-cli-commands)
- [Heroku Logs](https://devcenter.heroku.com/articles/logging)
- [Heroku Config Vars](https://devcenter.heroku.com/articles/config-vars)

---

## ✅ Checklist قبل الرفع

- [ ] تم تثبيت Heroku CLI
- [ ] تم تسجيل الدخول: `heroku login`
- [ ] تم إنشاء Git repository
- [ ] ملف `Procfile` موجود
- [ ] ملف `runtime.txt` موجود
- [ ] ملف `requirements.txt` محدث
- [ ] ملف `.gitignore` موجود
- [ ] تم إضافة Environment Variables
- [ ] تم اختبار الكود محلياً

---

## 🎯 الخطوات السريعة (TL;DR)

```bash
# 1. تسجيل الدخول
heroku login

# 2. الانتقال لمجلد AI
cd d:\projects\laravel\ChatbotProject\AI

# 3. تهيئة Git
git init
git add .
git commit -m "Initial commit"

# 4. إنشاء تطبيق Heroku
heroku create your-app-name

# 5. إضافة API Key
heroku config:set GOOGLE_API_KEY="your-key-here"

# 6. رفع الكود
git push heroku main

# 7. فتح التطبيق
heroku open

# 8. مراقبة اللوجز
heroku logs --tail
```

---

**تم إعداد هذا الدليل لمشروع THIET Assistant Chatbot** 🚀
