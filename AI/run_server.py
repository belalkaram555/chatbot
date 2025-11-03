#!/usr/bin/env python3

import subprocess
import sys
import os
import time

def kill_process_on_port(port):
    """إيقاف أي عملية تستخدم البورت المحدد باستخدام netstat و taskkill"""
    try:
        # استخدام netstat للبحث عن العمليات
        result = subprocess.run(
            f'netstat -ano | findstr :{port}',
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode == 0 and result.stdout.strip():
            lines = result.stdout.strip().split('\n')
            for line in lines:
                parts = line.split()
                if len(parts) >= 5:
                    pid = parts[-1]
                    if pid.isdigit():
                        print(f"🛑 إيقاف العملية PID: {pid} على البورت {port}")
                        kill_result = subprocess.run(
                            f'taskkill /PID {pid} /F',
                            shell=True,
                            capture_output=True,
                            text=True
                        )
                        if kill_result.returncode == 0:
                            print(f"✅ تم إيقاف العملية {pid}")
                            return True
        return False
    except Exception as e:
        print(f"⚠️ خطأ في البحث عن العمليات: {e}")
        return False

def check_virtual_env():
    """التحقق من وجود البيئة الافتراضية"""
    venv_path = os.path.join(os.getcwd(), '.venv')
    python_path = os.path.join(venv_path, 'Scripts', 'python.exe')
    
    if not os.path.exists(python_path):
        print("❌ البيئة الافتراضية غير موجودة!")
        print("قم بإنشائها أولاً:")
        print("python -m venv .venv")
        print(".venv\\Scripts\\activate")
        print("pip install -r requirements.txt")
        return None
    
    return python_path

def main():
    print("🚀 مشغل سيرفر الـ AI المستقر")
    print("="*50)
    
    # التحقق من البيئة الافتراضية
    python_path = check_virtual_env()
    if not python_path:
        return 1
    
    # إعدادات السيرفر
    port = 8082
    script_path = "api_server.py"
    
    # التحقق من وجود الملف
    if not os.path.exists(script_path):
        print(f"❌ الملف {script_path} غير موجود!")
        return 1
    
    # إيقاف أي عملية على البورت
    print(f"🔍 البحث عن عمليات على البورت {port}...")
    kill_process_on_port(port)
    time.sleep(2)  # انتظار لضمان إغلاق البورت
    
    # تشغيل السيرفر
    print(f"🚀 تشغيل السيرفر على البورت {port}...")
    print("💡 للإيقاف: اضغط Ctrl+C")
    print("="*50)
    
    try:
        # تشغيل السيرفر باستخدام البيئة الافتراضية
        process = subprocess.Popen(
            [python_path, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1,
            encoding='utf-8',
            errors='ignore'  # تجاهل أخطاء التشفير
        )
        
        # عرض المخرجات في الوقت الفعلي
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                try:
                    print(output.strip())
                except UnicodeEncodeError:
                    # تجاهل الأخطاء في العرض
                    pass
        
        # انتظار انتهاء العملية
        return_code = process.poll()
        if return_code != 0:
            print(f"❌ السيرفر توقف بخطأ (كود الخروج: {return_code})")
            return return_code
            
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف السيرفر بواسطة المستخدم")
        if 'process' in locals():
            process.terminate()
            process.wait()
        return 0
    except Exception as e:
        print(f"❌ خطأ في تشغيل السيرفر: {e}")
        return 1
    
    print("✅ تم إيقاف السيرفر بنجاح")
    return 0

if __name__ == "__main__":
    sys.exit(main())
