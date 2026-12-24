# Library: Company-Agnostic Prep Material

Knowledge that carries from one company's prep to the next. None of it is tied to a specific company. **Don't edit Library files inside a company prep.** Copy what you need into the module (problems via `bin/prep new-topic --from-library`, docs via `cp`), and harvest improvements back into the template afterwards (`playbooks/09_debrief_and_harvest.md`).

## System Design (`System_Design/`)
| Doc | What it is | Use it |
| :--- | :--- | :--- |
| `2.0_SD_Rubric_Example.md` | A generic five-pillar SD rubric | Default rubric when the company publishes none |
| `2.0a_SD_Interview_Playbook.md` | The 60-minute playbook: six phases, the **Three Passes** (scale → reliability → security), scripts, anti-patterns, diagram hygiene, the **/20 self-grade scorecard** (§7) | Read first; scorecard after every SD mock |
| `2.0b_Building_Blocks_and_Tech_Choices.md` | "Why this, not that" for edge, caching, databases, replication, queues, IDs, real-time delivery, probabilistic structures, observability; with quizzes | Reference; one limit + one failure mode per technology |
| `2.0c_Scale_Reliability_Security_Passes.md` | What goes in each pass (trigger → move → cost → sentence), with a worked Pastebin example and quizzes | When the passes are the gap |
| `2.0d_Back_of_Envelope_Estimation.md` | Conversions, sizes, latencies, throughput rules of thumb, availability math, a five-line template, drills | When estimates are the gap |
| `2.0e_SD_Cheat_Sheet_Components_NFRs_Patterns.md` | One-screen §0, 11 components with toggles, NFR say-templates, 36 tips, NFR talk tracks, 4 archetype skeletons | Night-before consolidated sheet; adapt it |

### Problems (`System_Design/Problems/<Name>/`: `Prompt.md` spoiler-free + `Reference.md` spoilers)
| Problem | Format | Import |
| :--- | :--- | :--- |
| URL Shortener | classic (warm-up) | `bin/prep new-topic --module 2 --id <id> --name URL_Shortener --from-library System_Design/Problems/URL_Shortener` |
| Twitter / News Feed | classic | `… --name Twitter_News_Feed --from-library System_Design/Problems/Twitter_News_Feed` |
| Google Search | classic | `… --from-library System_Design/Problems/Google_Search` |
| Chat / Messaging | classic | `… --from-library System_Design/Problems/Chat_Messaging` |
| File Storage & Sync (Dropbox) | classic | `… --from-library System_Design/Problems/File_Storage_Sync` |
| Ticket Booking (Ticketmaster) | classic | `… --from-library System_Design/Problems/Ticket_Booking` |
| Distributed Job Scheduler | classic infra | `… --from-library System_Design/Problems/Distributed_Job_Scheduler` |
| Payment System & Ledger | fintech classic | `… --from-library System_Design/Problems/Payment_System_Ledger` |
| ChatGPT (conversational AI) | AI-era; scarce-resource | `… --from-library System_Design/Problems/ChatGPT_Conversational_AI` (also imports the rate-limits deep dive as `<id>.1_…`) |
| Credit Inquiry System | **multi-part, interviewer-driven** | `… --from-library System_Design/Problems/Credit_Inquiry_System` |

## AI-Assisted Coding (`AI_Coding/`)
| Doc | What it is |
| :--- | :--- |
| `1.0_AI_Assisted_Round_Rubric_Example.md` | A four-pillar AI-assisted rubric + execution protocol + domain-trap table (fintech example) |
| `1.0a_Example_Walkthrough.md` | A full simulated 60-minute session showing the "driver" protocol |
| `1.6_AI_Fluency_Playbook.md` | The core: recruiter phrasing → behavior, the **milestone loop**, prompt templates, catch-list of AI failures, narration scripts, **clean-profile setup checklist** (§6), transcript self-grade (§7) |

### Problems (`AI_Coding/Problems/<Name>/`: `Prompt.md` + `Interviewer_Notes.md` with verified expected values)
| Problem | Notes |
| :--- | :--- |
| Cost-Based Rate Limiter Queue | 4 milestones (FIFO cost limit → sliding window → memory pressure → throughput policy); the notes include an **ideal prompt sequence** showing what a strong transcript looks like |
| Job Pipeline & Makespan | milestone format with built-in AI traps |

Import with `bin/prep new-topic --module 1 --id <id> --name <Name> --from-library AI_Coding/Problems/<Name>`.

## Behavioral (`Behavioral/`)
| Doc | What it is |
| :--- | :--- |
| `STAR_Box_Format.md` | Answer shape, the 6-step "outside the box" beat, failure-story rules, feedback/conflict/mentorship strong vs weak, delivery rules, never-say categories, coverage check |
| `Question_Bank_and_Values_Crosswalk.md` | Eight universal value categories, a crosswalk to fill per company, a tagged question bank, project deep-dive probes |
| `How_I_Use_AI.md` | Answer structure and follow-ups for "how do you use AI?" |
| `EM_Chat_Kit.md` | Hiring-manager chat: what they ask, 90-second walkthrough, interest map, a generic question bank with follow-ups, don't-ask list, team tailoring |

## Notes
- **Paths inside problem files are written for their imported location** (`Module_N_*/<rank>-<id>_<Name>/`), e.g. `../../.agents/AGENTS.md`. They don't resolve while the file sits in `Library/`.
- **`(verify)`** in a doc marks a fact not to state as certain in the room.
- **Legacy topic numbers.** Some foundation docs cite problems by the numbers they had in the original prep (mostly `2.0e` §0 and §1.13):

| Legacy # | Problem | In Library? |
| :--- | :--- | :--- |
| 2.1 | Webhook Notification System | No (company-specific; a candidate for harvest) |
| 2.2 | Transaction Ingestion Pipeline | No (company-specific) |
| 2.3 | Pay-by-Bank Embeddable Widget | No (company-specific) |
| 2.4 | ChatGPT Conversational AI | Yes |
| 2.5 | Geo-Distributed Rate Limiter | No (prompt only, never got a reference) |
| 2.6 | URL Shortener | Yes |
| 2.7 | Twitter / News Feed | Yes |
| 2.8 | Google Search | Yes |
| 2.9 | Credit Inquiry System | Yes |
| 2.10 | Payment System & Ledger | Yes |
| 2.11 | Chat / Messaging | Yes |
| 2.12 | File Storage & Sync | Yes |
| 2.13 | Ticket Booking | Yes |
| 2.14 | Distributed Job Scheduler | Yes |
| 1.3 | Rule Chain Evaluation | No (one-paragraph stub) |
| 1.7 | Job Pipeline & Makespan | Yes |
| 1.8 | Cost-Based Rate Limiter Queue | Yes |

**Not carried over, and why:** problems tied to the original company's products (webhooks, ingestion, pay-by-bank), and files whose content was mostly one person's mock transcript (the per-user rate limiter and its thread-safety deep dive, the reconciliation and webhook-handler coding mocks). They're good harvest candidates once rewritten as clean prompt + reference pairs.
