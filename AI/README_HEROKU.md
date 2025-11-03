# نشر RAG API Server على Heroku - دليل سريع

## 🎯 الخطوات الأساسية

### 1. التحضير (مرة واحدة فقط)

```bash
# تثبيت Heroku CLI من:
# https://devcenter.heroku.com/articles/heroku-cli

# تسجيل الدخول
heroku login
```

### 2. إعداد المشروع

```bash
# الانتقال لمجلد AI
cd AI

# تهيئة Git (إذا لم يكن موجود)
git init
git add .
git commit -m "Initial commit for Heroku deployment"
```

### 3. إنشاء التطبيق على Heroku

```bash
# إنشاء تطبيق جديد (اختر اسم فريد)
heroku create thiet-rag-api

# أو دع Heroku يختار اسم عشوائي
heroku create
```

### 4. إضافة متغيرات البيئة

```bash
# إضافة Google API Key (مطلوب)
heroku config:set GOOGLE_API_KEY="AIzaSyCGpooM1gbD5zVdA6OiV8dtDsRSRnRX6kQ"

# إضافة GROQ API Key (اختياري)
heroku config:set GROQ_API_KEY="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"
```

### 5. رفع الكود

```bash
# رفع على branch main
git push heroku main

# أو إذا كنت على master
git push heroku master
```

### 6. التحقق من التشغيل

```bash
# فتح التطبيق في المتصفح
heroku open

# مراقبة اللوجز
heroku logs --tail

# التحقق من حالة التطبيق
heroku ps
```

---

## 🔗 الروابط بعد النشر

- **API الرئيسي:** `https://your-app-name.herokuapp.com`
- **الوثائق التفاعلية:** `https://your-app-name.herokuapp.com/docs`
- **Health Check:** `https://your-app-name.herokuapp.com/health`

---

## 🔄 تحديث التطبيق

```bash
# بعد إجراء تعديلات
git add .
git commit -m "وصف التعديلات"
git push heroku main
```

---

## 🔗 ربط مع Laravel Backend

في ملف `.env` الخاص بـ Laravel:

```env
RAG_API_URL=https://your-app-name.herokuapp.com
```

في `app/Services/FastAPIService.php`:

```php
protected $baseUrl = 'https://your-app-name.herokuapp.com';
```

---

## ⚠️ ملاحظات مهمة

### 1. التخزين المؤقت
- Heroku يستخدم نظام ملفات مؤقت
- الملفات المرفوعة تُحذف عند إعادة التشغيل
- **الحل:** استخدم AWS S3 أو Google Cloud Storage

### 2. قاعدة البيانات
- ChromaDB تحتاج تخزين دائم
- **الحل:** استخدم Pinecone أو Weaviate أو Heroku Postgres مع pgvector

### 3. الخطة المجانية
- 512MB RAM
- ينام بعد 30 دقيقة من عدم الاستخدام
- 550 ساعة/شهر
- **الحل:** ترقية للخطة Hobby ($7/شهر) لتشغيل مستمر

---

## 🛠️ أوامر مفيدة

```bash
# عرض معلومات التطبيق
heroku info

# عرض المتغيرات البيئية
heroku config

# إعادة تشغيل التطبيق
heroku restart

# فتح dashboard
heroku dashboard

# حذف التطبيق
heroku apps:destroy --app your-app-name
```

---

## 📊 مراقبة الأداء

```bash
# عرض استهلاك الموارد
heroku ps

# عرض اللوجز الأخيرة
heroku logs -n 200

# متابعة اللوجز مباشرة
heroku logs --tail
```

---

## 🐛 حل المشاكل

### التطبيق لا يعمل؟
```bash
heroku logs --tail
```

### خطأ في Port binding؟
تأكد من أن الكود يستخدم `PORT` من environment variables

### المكتبات لا تُثبت؟
تأكد من `requirements.txt` يحتوي على إصدارات محددة

---

## 📚 للمزيد من التفاصيل

راجع ملف `HEROKU_DEPLOYMENT.md` للدليل الشامل

---

**جاهز للنشر! 🚀**
