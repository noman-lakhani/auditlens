# Publishing and hosting guide

**Approval checkpoint.** Nothing has been published. Review the name, screenshots, files and proposed MIT license before taking any of these steps. Confirm the copyright attribution and license terms. The template uses “AuditLens contributors.” You can choose a different license before release.

## Three different decisions

| Decision | Meaning |
|---|---|
| GitHub repository | Shares source code and files. Visitors need Python to run a local copy. |
| Hosted app | Runs Python on a server. Visitors use a browser. The operator must consider uploaded data, logging, access and capacity. |
| Custom domain | A separate address you own and configure for a hosted service. A streamlit.app subdomain does not require buying a domain. No custom domain is needed for this portfolio. |

## 1. Inspect the clean release

After approval, unzip the prepared source package in a new location. The ZIP contains the project files directly. Open the extracted folder in Finder and rename it AuditLens if desired. Check that portfolio.py is immediately inside it. Use Command+Shift+Period to see hidden files. Expect .gitignore and .streamlit/config.toml. Stop if you see .env, credentials, secrets.toml, .venv, development logs or private documents. Never drag the entire working directory into an upload form. Use only the reviewed release copy.

Read README.md and follow its fresh-install instructions. Run the tests. Keep any changes to sensitive settings outside the publishing folder. The allowlist in .gitignore deliberately excludes new files until explicitly reviewed.

## 2. Publish code after separate approval

1. Install and sign in to [GitHub Desktop](https://desktop.github.com/). In the app choose **File → Add Local Repository**. Choose the extracted AuditLens folder. If Desktop says that it is not a repository, choose the option to create one there. Confirm the final path points to the folder containing README.md, not a second empty nested folder. Leave the supplied README, license and ignore file intact.
2. Review every filename in Changes, including data files and screenshots. Look at the actual file contents. Confirm that only the listed fictional fixtures are included. If the app already made an initial commit, inspect its file list in History before publishing.
3. Commit the reviewed files locally with a descriptive message such as “Prepare fictional AuditLens portfolio demonstration.” This saves history locally. It does not publish anything.
4. Only when authorized, click **Publish repository**. Start private. Check the remote file list and README links. Converting the project to public visibility is a separate decision. Do not add secrets to GitHub for this demo.

See [GitHub's repository instructions](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository) and [GitHub Desktop guidance](https://docs.github.com/en/desktop/adding-and-cloning-repositories/adding-an-existing-project-to-github-using-github-desktop).

## 3. Preview a hosted demo only after hosting approval

1. Review the hosting provider’s current terms, quotas, access permissions and privacy settings. Use a private preview first. Do not assume private hosting is available on a given plan.
2. Confirm that portfolio.py, requirements.txt and .streamlit/config.toml are at the repository root or in the indicated configuration folder. The packaged configuration leaves the network address to the host. Both Mac launchers explicitly bind to loopback.
3. At [Streamlit Community Cloud](https://share.streamlit.io/), sign in with GitHub. Select **Create app → Yup, I have an app**. Choose the authorized repository and the approved branch. Set the entry point to **portfolio.py**. Never choose app.py for a public host.
4. Open advanced settings. Choose the tested Python 3.15 version if available. If unavailable, test installation and the full suite on the proposed alternative first. Do not add API keys, secrets or a client-data connection. Confirm the dependency installation on the host OS. Only after hosting approval should you select Deploy.
5. Check the private preview in two browser sessions. Verify fictional branding, no file upload controls, no connected AI options, correct balances, keyboard access and downloadable samples. Inspect the host logs for error detail and watch cold starts, memory and concurrency. If any private workflow is accessible, stop the service.
6. A public URL requires separate approval. Copy the running app address from your browser and test it in a signed-out private window when public access is approved. A chosen streamlit.app subdomain is usually adequate. A separately registered domain requires a host that supports domain mapping, DNS and HTTPS. Do not purchase a domain for this step.

See the [official Community Cloud deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Deployment assessment

The fictional demo is a candidate for a supervised private preview. A fresh local installation and suite passed on Apple Silicon. Linux package installation, the hosting platform’s Python choices, capacity, cold starts and concurrent user behavior were not verified on a hosted service. The prepared virtual environment occupied about 452 MB of disk on this Mac. That number does not estimate server RAM. DataFrames, PDF parsing and Excel generation require per-session memory. Build capacity measurements on the proposed host before opening access. No production authorization, security certification or real client workflow is implied.


## 4. Check and update the website

Verify Overview shows Harborline, 30 accounts, nine flagged and four at planning level. Visit all ten pages. Try the planted import errors, confirm PDF review is required and check the AI selector offers only offline rules. Download the six-sheet workbook and compare the flagged rows. Check the phone layout and test another session. Never enter real financial data.

For future changes work in the local GitHub Desktop repository. Run the README tests first. Review Changes for accidental files, commit and choose **Push origin** only when ready to update the connected branch. Community Cloud monitors that branch. Watch the build logs and repeat the smoke checks above. If an update breaks the app, revert the change in History and push the reviewed revert. See [Streamlit app updates](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/edit-your-app).
