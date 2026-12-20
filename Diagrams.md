# SCPRMS System Diagrams

## Entity Relationship Diagram
```mermaid
erDiagram
 USER ||--o| STUDENT : has
 USER ||--o| COMPANY : has
 COMPANY ||--o{ JOB : posts
 STUDENT ||--o{ APPLICATION : submits
 JOB ||--o{ APPLICATION : receives
 STUDENT ||--o{ PLACEMENT_RECORD : earns
 USER { int id PK string name string email string role }
 STUDENT { int id PK int user_id FK string roll_number float cgpa }
 COMPANY { int id PK int user_id FK string company_name boolean approved }
 JOB { int id PK int company_id FK string title float package_lpa float min_cgpa }
 APPLICATION { int id PK int student_id FK int job_id FK string status }
 PLACEMENT_RECORD { int id PK int student_id FK string company_name float package_lpa }
```

## Application workflow
```mermaid
flowchart TD
 A[Company submits job] --> B[Admin reviews job]
 B -->|Approved| C[Job visible to students]
 B -->|Rejected| X[Job not published]
 C --> D[Student opens job]
 D --> E{CGPA meets minimum?}
 E -->|No| F[Application blocked]
 E -->|Yes| G{Already applied?}
 G -->|Yes| H[Duplicate blocked]
 G -->|No| I[Application submitted]
 I --> J[Company reviews applicant]
 J --> K[Shortlisted / Rejected / Selected]
 K --> L[Placement record if selected]
```
