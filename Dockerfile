# हल्का और आधिकारिक Python इमेज
FROM python:3.11-slim

# कंटेनर के अंदर कार्य निर्देशिका (working directory) सेट करें
WORKDIR /app

# प्रोजेक्ट की फ़ाइलें कंटेनर में कॉपी करें
COPY app.py .

# Python आउटपुट को तुरंत कंसोल पर दिखाने के लिए सेटिंग
ENV PYTHONUNBUFFERED=1

# ऐप चलाएँ
CMD ["python", "app.py"]

