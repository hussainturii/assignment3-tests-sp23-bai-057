# Assignment 3 - Selenium tests

Hussain Raza | SP23-BAI-057 | CSC418

22 independent Python/pytest Selenium cases use the real Google Chrome browser with `--headless=new`. Each case receives a fresh browser and uses unique test records, which are removed through the UI during cleanup. There are no database mocks or direct API CRUD calls.

Cases cover page identity, required name, required email, invalid email browser validation, adding a student, program persistence, refresh persistence, name search, email search, no-match results, clearing search, edit prefilling, editing name, editing program, cancelling edits, deleting records, cancelling deletion, duplicate-email rejection, HTML escaping, apostrophes, server-side blank-name rejection and server-side invalid-email rejection.

Build and execute:

```sh
docker build -t assignment3-tests:latest .
mkdir -p reports && chmod 777 reports
docker run --rm --network host --shm-size=512m \
  -e APP_URL=http://127.0.0.1:8090 -v "$PWD/reports:/reports" assignment3-tests:latest
```

Produces JUnit XML, a self-contained HTML report, success screenshots and failure screenshots. The application Jenkinsfile fetches this repository and archives the test commit SHA alongside the application commit SHA.

Application repository: https://github.com/hussainturii/assignment3-sp23-bai-057
