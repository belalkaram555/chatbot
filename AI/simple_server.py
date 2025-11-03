#!/usr/bin/env python3
"""
مشغل السيرفر البسيط - حل نهائي لمشاكل البورت والتشفير
"""

import subprocess
import sys
import os

def main():
    print("🚀 مشغل السيرفر البسيط")
    print("="*40)
    
    # إيقاف العمليات على البورت 8082
    print("🛑 إيقاف العمليات على البورت 8082...")
    try:
        subprocess.run('taskkill /F /IM python.exe', shell=True, capture_output=True)
        subprocess.run('taskkill /F /IM uvicorn.exe', shell=True, capture_output=True)
    except:
        pass
    
    # انتظار قصير
    import time
    time.sleep(2)
    
    # تشغيل السيرفر
    print("🚀 تشغيل السيرفر...")
    print("💡 للإيقاف: اضغط Ctrl+C")
    print("="*40)
    
    # التحقق من البيئة الافتراضية
    venv_python = os.path.join('.venv', 'Scripts', 'python.exe')
    if os.path.exists(venv_python):
        python_cmd = venv_python
    else:
        python_cmd = 'python'
    
    try:
        # تشغيل السيرفر مباشرة
        subprocess.run([python_cmd, 'api_server.py'], check=True)
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف السيرفر")
    except subprocess.CalledProcessError as e:
        print(f"❌ خطأ في تشغيل السيرفر: {e}")
        return 1
    except Exception as e:
        print(f"❌ خطأ غير متوقع: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
