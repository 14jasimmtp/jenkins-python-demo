# Day 8 • Run your first Jenkins build

Start here if you use Windows, WSL and Docker Compose v2. Use a fresh copy under your WSL home directory. Run commands from the directory containing compose.yaml. This lab uses a local controller, one Linux build agent and a disposable GitHub repository. Keep the lab private to your computer. Run only code you trust.

## 1. Start the controller

If you saved the ZIP in Windows Downloads, run these commands in WSL. Replace YOUR_WINDOWS_USER with the folder name under /mnt/c/Users. If needed, install unzip with `sudo apt-get update && sudo apt-get install -y unzip`.

```bash
cd ~
unzip "/mnt/c/Users/YOUR_WINDOWS_USER/Downloads/day8-jenkins.zip"
cd ~/day8-jenkins
docker version
docker compose version
docker compose up -d controller
docker compose logs -f controller
```

Check that Docker reports both Client and Server. If the server is unreachable, start your Docker engine. When using Docker Desktop, check that WSL integration is enabled for your distribution. Wait for Jenkins to finish starting. Ctrl+C exits the log view and leaves the container running.

Open http://localhost:8090/ on Windows. Get the one-time unlock password locally.

```bash
docker compose exec controller cat /var/jenkins_home/secrets/initialAdminPassword
```

Unlock Jenkins, choose **Install suggested plugins**, create your first administrator and set the Jenkins URL to http://localhost:8090/. Save and start using Jenkins. Keep the password and logs private.

In **Manage Jenkins → Plugins**, verify **Git** is installed and install **Role-based Authorization Strategy** from Available plugins if necessary. Restart if requested. The Git plugin provides checkout. The role plugin controls who can perform actions. Neither installs Python on the build machine.

## 2. Give the controller a worker

Go to **Manage Jenkins → Nodes → Built-In Node → Configure**. Set executors to 0 and save. The controller schedules jobs, serves the UI and records the results. A node is a machine or container where work can run. Its agent process connects to Jenkins, and an executor is a slot for a running task.

Go to **Manage Jenkins → Nodes → New Node**. Enter `linux-1`, select **Permanent Agent**, then Create.

| Setting | Value |
| --- | --- |
| Number of executors | 1 |
| Remote root directory | /home/jenkins/agent |
| Labels | linux python |
| Usage | Only build jobs with label expressions matching this node |
| Launch method | Launch agent by connecting it to the controller |

Save and open **linux-1**. Offline is expected until the agent connects. Locate the launch command and copy only the 64 hexadecimal characters after `-secret`. Leave out quotes. In WSL run the following and paste when prompted. The prompt hides your input.

```bash
bash connect-agent.sh
docker compose logs --tail=30 agent
docker compose exec agent python3 --version
docker compose exec agent git --version
```

Confirm **linux-1** is online with one idle executor. The agent Dockerfile installs Python and Git. A label only describes a capability. It never installs software.

### How the connection works

- Windows reaches port 8090 on the host, which Docker forwards to 8080 in the controller.
- The agent uses Compose DNS to reach http://controller:8080/ over the internal network. Its own localhost would point back to itself. WebSocket uses this same HTTP port.
- The helper stores the agent secret in `.local/agent_key`. Compose mounts it into the agent as a file. The environment contains an @file reference. A process with access to that agent may read the file. Never run untrusted builds here or upload this directory. The agent has no Docker socket or controller home mount.
- The jenkins_home volume holds your configuration, jobs and build history. The agent_work volume holds workspaces, which can be reused between builds.

## 3. Put a tiny project on GitHub

On GitHub create a new repository called `jenkins-day8-demo`. For the simplest exercise make this sample public and initialize it with a README. Check that the branch is main. Use **Add file → Upload files**. From WSL you can open the sample directory in Explorer with `explorer.exe demo`. Upload just **app.py**, **test_app.py** and **build.sh** to the root. Commit the change. Keep your regular projects, credentials and lab configuration separate.

For a private repository you own, create a fine-grained GitHub token for that repository with Contents read-only and an expiry. In Jenkins, under **Manage Jenkins → Credentials → System → Global credentials → Add Credentials**, choose **Username with password**. Enter your GitHub username and use the token as the password. Give it an ID such as `day8-github-read`. Select this credential for checkout. Keep tokens out of URLs, scripts and logs.

## 4. Build from the Jenkins dashboard

Choose **New Item → Freestyle project**. Use the name `day8-python` and create it at the dashboard root. A job stores the steps. Each numbered run of the job is a build.

| Section | What to set |
| --- | --- |
| General | Enable **Restrict where this project can be run**. Use `linux && python`. |
| Source Code Management | Select Git. Paste the HTTPS clone URL from the GitHub Code button. |
| Credentials | None for the public sample, or select the saved credential for a private repo. |
| Branch Specifier | Replace the default with `*/main` if your branch is main. |
| Build Steps | Add **Execute shell**. Enter `sh build.sh`. |
| Post-build Actions | Add **Archive the artifacts**. Enter `dist/order.zip`. Under Advanced, enable archiving only for successful builds if available. |

Save, click **Build Now**, then select the build number and **Console Output**. Find the commit, `Node: linux-1`, two passing tests, and `Finished: SUCCESS`. Download the artifact from the build page and verify that it contains app.py.

Read demo/build.sh. Jenkins checks out the repository into the workspace before running the shell step. The script prints the worker and commit, clears the old ZIP, runs two unit tests, runs the app and packages it. With `set -e`, a failed test stops the script with a nonzero status. Jenkins marks this shell step as failed. A successful package is an artifact you can retrieve later.

## 5. Turn a manual run into continuous integration

In **day8-python → Configure → Triggers** enable **Poll SCM**. Enter the following schedule and save.

```text
H/5 * * * *
```

Every five minutes Jenkins checks for a change, using a stable minute offset for this job. The five fields are minute, hour, day of month, month and day of week. The GitHub repository does not need to reach your laptop.

1. Edit app.py in GitHub. Change `return price * quantity` to `return price + quantity`. Commit to main.
2. Wait for the automatic build. Check the job's **Git Polling Log** or **Polling Log** if needed. In Console Output, identify why you got 53 instead of 150. Wait for the failed run before fixing the code so polling can see both commits separately.
3. Restore multiplication and commit again. Confirm the next build succeeds and shows the new commit.

CI tests changes as they are integrated. Continuous delivery keeps a tested release ready to deploy. Continuous deployment also deploys passing changes automatically. This lab stops at CI and an archived artifact.

## 6. Give two users different permissions

Do this while the original administrator is the only account. Keep that session open. Under **Manage Jenkins → Security** keep Jenkins' own user database, disable self-signup and select **Role-Based Strategy** for authorization. Save. Under **Manage Jenkins → Manage and Assign Roles** check **Manage Roles** and **Assign Roles**. Verify the original username has a global role with **Overall/Administer**. Preserve it. Never grant admin to anonymous or authenticated.

Use **Manage Jenkins → Users → Create User** to add `dev1` and `viewer1`. Use separate passwords. Return to **Manage and Assign Roles → Manage Roles** and create these roles. Save.

| Scope | Role | Pattern | Grants |
| --- | --- | --- | --- |
| Global | basic | All Jenkins | Overall/Read |
| Item | builder | `^day8-python$` | Job/Read and Job/Build |
| Item | reader | `^day8-python$` | Job/Read |

In **Assign Roles**, add both usernames as users in the global section and tick basic for each. In the item section add them again, then select builder for dev1 and reader for viewer1. Save. Leave Job/Configure unchecked for both. Check that no other group grants broad job permissions.

Test in a separate private window, logging out between users. dev1 should see the build log and be able to trigger a build. viewer1 should see the log without Build Now. Neither should be able to edit the shell step. Admin keeps full access.

## 7. Practice and troubleshoot

**Queue experiment.** Run `docker compose stop agent` while idle, then click Build Now. Inspect the queue. Restore the agent with `docker compose start agent`. The pending build can run when its matching executor is available.

| Symptom | What to check |
| --- | --- |
| Browser cannot connect | Run `docker compose ps` and `docker compose logs --tail=30 controller`. If port 8090 is busy, change only 8090 in compose.yaml, recreate the controller and use the new host port in the browser and Jenkins URL. |
| Agent offline | Check the exact node name and launch method. Run `docker compose logs --tail=30 agent` locally. If the secret was mistyped, run the helper again with the linux-1 secret. |
| Build stays queued | Confirm the node is online and idle. Node labels are space-separated. The job uses `linux && python`. |
| No revision to build | Compare the GitHub branch name and clone URL with the Git settings. Check credentials for private repositories. |
| Cannot open build.sh | On GitHub, check that the file is at the repository root with the correct case and Linux LF line endings. |
| No matching artifact | Look above the archive message for the first failing command. Check the exact output path. |
| User sees no jobs | Check the basic global role and item assignments, including the exact job name and letter case. |

To stop both containers after the lab, use `docker compose stop`. Resume with `docker compose start controller`, wait for the dashboard, then run `docker compose start agent`. If the containers were removed, use `docker compose up -d controller` and then `docker compose up -d agent`. Avoid `docker compose down -v` unless you mean to erase the lab's volumes.

## Check your understanding

1. Why does the build wait when the dashboard still works? The dashboard runs on the controller. Only the agent has a matching executor.
2. Why can dev1 run the job without changing it? Job/Build and Job/Configure are separate permissions.
3. What proves you tested the intended change? Match the commit printed by the build with GitHub, then verify the node, test results and final status.

## References

- [Install Jenkins with Docker](https://www.jenkins.io/doc/book/installing/docker/)
- [Using Jenkins agents](https://www.jenkins.io/doc/book/using/using-agents/)
- [Inbound agent connection and file secrets](https://github.com/jenkinsci/remoting/blob/master/docs/inbound-agent.md)
- [Git plugin](https://plugins.jenkins.io/git/)
- [Role-based Authorization Strategy](https://plugins.jenkins.io/role-strategy/)
- [Jenkins permissions](https://www.jenkins.io/doc/book/security/access-control/permissions/)
