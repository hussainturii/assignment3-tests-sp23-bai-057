FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends wget ca-certificates \
    && wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -O /tmp/chrome.deb \
    && apt-get install -y --no-install-recommends /tmp/chrome.deb \
    && rm -f /tmp/chrome.deb && rm -rf /var/lib/apt/lists/*
WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && python -c "from selenium import webdriver; o=webdriver.ChromeOptions(); o.add_argument('--headless=new'); o.add_argument('--no-sandbox'); o.add_argument('--disable-dev-shm-usage'); d=webdriver.Chrome(options=o); print(d.capabilities['browserVersion']); d.quit()" \
    && chmod -R a+rX /root/.cache/selenium
COPY . .
CMD ["sh", "-c", "pytest -v --junitxml=/reports/junit.xml --html=/reports/test-results.html --self-contained-html; status=$?; chmod -R a+rwX /reports; exit $status"]
