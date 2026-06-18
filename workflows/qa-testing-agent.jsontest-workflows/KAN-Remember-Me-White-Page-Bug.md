{
  "name": "first agent",
  "nodes": [
    {
      "parameters": {
        "options": {}
      },
      "type": "@n8n/n8n-nodes-langchain.chatTrigger",
      "typeVersion": 1.4,
      "position": [
        32,
        -256
      ],
      "id": "05edec22-9ad4-4890-ae09-c24b391831f8",
      "name": "When chat message received",
      "webhookId": "3c8c7938-7775-4d94-80f3-2920faa0e999"
    },
    {
      "parameters": {
        "options": {
          "systemMessage": "You are a QA automation engineer with 15 years of experience, u will get a details of jira ticket through the chat, your task is to basically to create a jira ticket with proper steps to reproduce and proper instructions like jira, use the Jira tool attached."
        }
      },
      "type": "@n8n/n8n-nodes-langchain.agent",
      "typeVersion": 3.1,
      "position": [
        304,
        -256
      ],
      "id": "bc7e4851-41db-40c0-bf46-932bd6db8044",
      "name": "AI Agent"
    },
    {
      "parameters": {
        "model": {
          "__rl": true,
          "mode": "list",
          "value": "claude-sonnet-4-6",
          "cachedResultName": "Claude Sonnet 4.6"
        },
        "options": {}
      },
      "type": "@n8n/n8n-nodes-langchain.lmChatAnthropic",
      "typeVersion": 1.5,
      "position": [
        128,
        -32
      ],
      "id": "a1efb4c4-744c-4923-bcc6-a8b486e91cbc",
      "name": "Anthropic Chat Model",
      "credentials": {
        "anthropicApi": {
          "id": "2GojuYlBDWMx0Hxy",
          "name": "Anthropic account"
        }
      }
    },
    {
      "parameters": {},
      "type": "@n8n/n8n-nodes-langchain.memoryBufferWindow",
      "typeVersion": 1.4,
      "position": [
        320,
        -48
      ],
      "id": "b1a38808-a0bb-4dde-85d3-79e71c533e6e",
      "name": "Simple Memory"
    },
    {
      "parameters": {
        "project": {
          "__rl": true,
          "value": "10001",
          "mode": "list",
          "cachedResultName": "kanchan-new-jira-project"
        },
        "issueType": {
          "__rl": true,
          "value": "10007",
          "mode": "list",
          "cachedResultName": "Bug"
        },
        "summary": "=Test workflow for White Page bug after clicking Remember Me button during Login",
        "additionalFields": {}
      },
      "type": "n8n-nodes-base.jiraTool",
      "typeVersion": 1,
      "position": [
        464,
        -48
      ],
      "id": "6416885b-6812-4546-a8e9-71643b74b384",
      "name": "Create an issue in Jira Software",
      "credentials": {
        "jiraSoftwareCloudApi": {
          "id": "zZjZIfJf74pIbyqo",
          "name": "Jira SW Cloud account 2"
        }
      }
    },
    {
      "parameters": {
        "authentication": "oAuth2",
        "resource": "file",
        "owner": {
          "__rl": true,
          "value": "kanchan00",
          "mode": "list",
          "cachedResultName": "kanchan00",
          "cachedResultUrl": "https://github.com/kanchan00"
        },
        "repository": {
          "__rl": true,
          "value": "ai-sdet-framework",
          "mode": "list",
          "cachedResultName": "ai-sdet-framework",
          "cachedResultUrl": "https://github.com/kanchan00/ai-sdet-framework"
        },
        "filePath": "=test-workflows/KAN-Remember-Me-White-Page-Bug.md",
        "fileContent": "=# 🐛 BUG REPORT & TEST WORKFLOW
## [BUG] White Page displayed after clicking 'Remember Me' button during Login
### Project: kanchan-new-jira-project

---

## 📋 Bug Summary
When a user enters valid credentials and clicks the **'Remember Me'** button followed by the **'Submit'** button on the Login page, the application renders a **completely white/blank page** instead of redirecting to the Dashboard.

---

## 🔹 Steps to Reproduce
1. Navigate to the **Login page** of kanchan-new-jira-project
2. Enter a **valid username**
3. Enter a **valid password**
4. Click on the **'Remember Me'** checkbox/button
5. Click on the **'Submit'** button
6. Observe the page after login attempt

---

## ✅ Expected Result
- User should be successfully logged in
- User should be **redirected to the Dashboard**
- Dashboard should be **fully rendered** with all content and components

---

## ❌ Actual Result
- After clicking Submit with Remember Me enabled
- The application renders a **completely white page**
- No content, no error message, no redirection occurs

---

## 🔥 Severity & Priority
| Field       | Value  |
|-------------|--------|
| Severity    | High   |
| Priority    | High   |
| Type        | Bug    |
| Environment | kanchan-new-jira-project |
| Browser     | All Browsers |

---

## 🧪 Test Workflow

### Test Case 1: Login with Remember Me - Verify Page Render
| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to Login page | Login page is displayed |
| 2 | Enter valid username | Username is entered |
| 3 | Enter valid password | Password is entered |
| 4 | Click 'Remember Me' button | Remember Me is checked/enabled |
| 5 | Click 'Submit' button | User is redirected to Dashboard |
| 6 | Observe rendered page | Dashboard is fully loaded |

### Test Case 2: Login WITHOUT Remember Me - Verify Page Render
| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to Login page | Login page is displayed |
| 2 | Enter valid username | Username is entered |
| 3 | Enter valid password | Password is entered |
| 4 | Do NOT click 'Remember Me' | Remember Me is unchecked |
| 5 | Click 'Submit' button | User is redirected to Dashboard |
| 6 | Observe rendered page | Dashboard is fully loaded |

### Test Case 3: Login with Invalid Credentials + Remember Me
| Step | Action | Expected Result |
|------|--------|----------------|
| 1 | Navigate to Login page | Login page is displayed |
| 2 | Enter invalid username | Username is entered |
| 3 | Enter invalid password | Password is entered |
| 4 | Click 'Remember Me' button | Remember Me is checked/enabled |
| 5 | Click 'Submit' button | Error message is displayed |
| 6 | Observe rendered page | Error message shown, no white page |

---

## 🔁 Related Bugs
| Issue Key | Description |
|-----------|-------------|
| KAN-1     | 500 Internal Server Error on Remember Me |
| KAN-2     | 500 Internal Server Error on Remember Me (Duplicate) |
| KAN-4     | Blank Dashboard after clicking Remember Me |

---

## 📝 Notes
- This bug appears to be related to the **Remember Me** feature implementation
- Possibly caused by a broken redirect or missing session/cookie handling
- Needs investigation by the **Backend + Frontend** team
- Regression testing required after fix

---
*Created by: QA Automation Engineer*
*Project: kanchan-new-jira-project*
",
        "commitMessage": "=feat: Add test workflow for White Page bug on Remember Me button - KAN Bug Report"
      },
      "type": "n8n-nodes-base.githubTool",
      "typeVersion": 1.1,
      "position": [
        560,
        48
      ],
      "id": "3c075bf1-4317-409c-a81e-902a09c95452",
      "name": "Create a file in GitHub",
      "webhookId": "bb3ad5c3-bc97-4c19-8e89-46806555a3ce",
      "credentials": {
        "githubOAuth2Api": {
          "id": "851xmnJCmLkCHAmB",
          "name": "GitHub account"
        }
      }
    }
  ],
  "pinData": {},
  "connections": {
    "When chat message received": {
      "main": [
        [
          {
            "node": "AI Agent",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Anthropic Chat Model": {
      "ai_languageModel": [
        [
          {
            "node": "AI Agent",
            "type": "ai_languageModel",
            "index": 0
          }
        ]
      ]
    },
    "Simple Memory": {
      "ai_memory": [
        [
          {
            "node": "AI Agent",
            "type": "ai_memory",
            "index": 0
          }
        ]
      ]
    },
    "Create an issue in Jira Software": {
      "ai_tool": [
        [
          {
            "node": "AI Agent",
            "type": "ai_tool",
            "index": 0
          }
        ]
      ]
    },
    "Create a file in GitHub": {
      "ai_tool": [
        [
          {
            "node": "AI Agent",
            "type": "ai_tool",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": false,
  "settings": {
    "executionOrder": "v1",
    "binaryMode": "separate",
    "availableInMCP": false
  },
  "versionId": "821c6ec9-0220-41dc-8455-345faab4bc7c",
  "meta": {
    "templateCredsSetupCompleted": true,
    "instanceId": "185ad4fd03a98925fab800391084ffbd870252de75e51ff3bb140672fead3e57"
  },
  "nodeGroups": [],
  "id": "vfFsJV135VNIfmXo",
  "tags": []
}