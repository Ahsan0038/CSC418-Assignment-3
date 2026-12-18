# CSC418 Assignment 3 | FA23-BSE-038

The midterm portal and three HTTP tests are unchanged. Jenkins replaces the old Actions workflow. The Flask receiver runs on Windows outside Docker. Use PowerShell from the extracted folder containing Jenkinsfile for each terminal.

## 1. Run the portal

Start Docker Desktop in Linux container mode. Check Python 3.10+, Git and Docker Compose.

    python --version
    git --version
    docker compose version
    docker info
    python -m unittest -v
    python portal.py

Open http://127.0.0.1:5000 and submit a name, FA23-BSE-038, a title and https://example.com/project. Refresh to check persistence. Try a missing registration and an invalid URL. Capture the saved row and validation feedback. Stop with Ctrl+C.

## 2. Start the receiver in its own terminal

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe receiver.py

Keep this terminal open for every build. The receiver listens on all interfaces on port 5001. Use a trusted network and stop it after the demo. In a second terminal run the optional local check.

    python run_tests.py --send
    Get-Content test-report.json

Local checks have a local run ID. Use Jenkins reports for the submission.

## 3. Push to your own empty GitHub repository

Replace YOUR_USERNAME and the repository name as needed. Keep credentials out of the URL.

    git init -b main
    git add .
    git status
    git commit -m "Set up Jenkins CI for the submission portal"
    git remote add origin https://github.com/YOUR_USERNAME/csc418-assignment3.git
    git push -u origin main

## 4. Configure Jenkins

    docker compose up -d controller
    docker compose exec controller cat /var/jenkins_home/secrets/initialAdminPassword

If the password file is still being created, wait and repeat the second command. Unlock http://localhost:8080, install suggested plugins including Git and Pipeline, then create the admin account. Keep passwords and agent secrets out of screenshots.

1. Open Manage Jenkins > Nodes > Built-In Node > Configure. Set executors to 0 and save.
2. Under Nodes choose New Node. Create a permanent agent named fa23-bse-038-linux. Set executors to 1, remote root to /home/jenkins/agent and labels to fa23-bse-038-linux. Restrict usage to matching label jobs. Choose Launch agent by connecting it to the controller. Save.
3. Open the offline node. Copy only the value following -secret in its connection command. Create .env in the project folder with one line, replacing the placeholder below. This file is ignored by Git.

       AGENT_SECRET=PASTE_SECRET_HERE

4. Start the agent and check its status.

       docker compose up -d --build agent
       docker compose ps
       docker compose logs --tail 20 agent
       docker stats --no-stream

The agent connects over WebSocket. Check the node is online. The controller gets 1.5 CPUs and 2 GB, the agent 1 CPU and 1 GB. Both volumes persist separately. Capture the node settings, containers and limits without showing secrets.

## 5. Create the job

New Item > fa23-bse-038-assignment-pipeline > Pipeline. Select Pipeline script from SCM, Git, your HTTPS repository URL, branch */main and script path Jenkinsfile. For a private repository use Jenkins credentials with read access. Save and click Build Now once to register polling. Jenkins checks for changes every minute. Allow each build to finish before pushing another change.

Check the node name in Environment Check, the stage view, Console Output, archived ci-report.json and the matching build number in test-report.json. The agent posts to http://host.docker.internal:5001/report. The receiver retains a copy of every delivery in report-history.

## 6. Demonstrate success, failure and repair

1. Capture the first successful build with three passing tests.
2. In portal.py temporarily replace only the line `if not valid:` with `if False:` at the same indentation. This bypasses URL rejection. Leave the tests unchanged.

       git add portal.py
       git commit -m "Demonstrate URL validation regression"
       git push

3. Wait for the automatic failed build. Confirm two passes and one failure. Capture the failed stage, archived report and received JSON before fixing the code. The test stage records FAILURE while allowing reporting to continue.
4. Restore `if not valid:` and save.

       git add portal.py
       git commit -m "Restore submission URL validation"
       git push

5. Capture the corrected automatic build, three passes, updated JSON and build history.

## 7. Demonstrate queueing

    docker compose exec agent ls -la /home/jenkins/agent/workspace/fa23-bse-038-assignment-pipeline
    docker compose stop agent
    docker compose ps -a

Keep the controller running. Click Build Now. Capture the waiting job and offline node. Then run these commands.

    docker compose start agent
    docker stats --no-stream

Capture the same queued run executing on the reconnected agent, its result and the workspace. Submit the GitHub URL, Jenkinsfile, README and your own screenshots and reports. Include registration-based names in the evidence. To pause both containers after the demonstration use docker compose stop.
