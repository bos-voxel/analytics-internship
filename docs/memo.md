**Name:** Sivani Devarapalli  

## 1. Overview

For this assignment, I analyzed 99 call transcripts with AI-extracted safety and non-safety use cases. The goal was to understand how reliable these extracted labels are and identify meaningful non-safety opportunities.

To approach this, I did the following steps:
- Parsed and structured all JSON files  
- Looked at how often labels repeat  
- Identified inconsistencies and quality issues  
- Grouped similar labels into broader categories  
- Used those patterns to derive insights  


## 2. Observations on Data Quality

### 2.1 Labels are highly fragmented

Most labels appear only once or twice. The only label that appears more frequently is **“PPE compliance monitoring” (8 times)**.

This suggests that:
- The model uses different wording for similar concepts  
- There is no consistent set of categories  
- The output appears diverse but is actually fragmented  

In simple terms, the same idea is being expressed in multiple ways.


### 2.2 Lack of standardization

When I initially tried grouping labels, most of them fell into “Other”.

After applying a simple keyword-based grouping, clearer patterns emerged:
- Operational Monitoring → 183  
- Safety Monitoring → 146  
- Workflow Management → 79  
- Analytics & Reporting → 46  

This shows that structure exists, but it is not reflected in the raw labels.

### 2.3 Weak separation between safety and non-safety

Similar types of use cases appear in both safety and non-safety categories, such as:
- monitoring  
- analytics  
- action tracking  

For example, similar concepts such as tracking actions or monitoring activity appear under both safety and non-safety labels with slightly different wording, indicating inconsistency in classification.

This suggests the model does not clearly distinguish between safety and non-safety.

### 2.4 Some labels are too abstract

Some labels are very high-level, for eg:
- “Enterprise analytics”  
- “Operational productivity enhancement”

These are difficult to validate because they are not tied to specific actions in the transcript.

## 3. Key Patterns Identified

Despite inconsistencies, a few clear patterns appear across the dataset:
- Monitoring of behavior and activity  
- Tracking and managing actions  
- Using data for reporting and trends  

These patterns helped identify the main opportunities.

## 4. Top Non-Safety Opportunities

### 4.1 Workflow & Action Management

Many use cases involve:
- assigning tasks  
- tracking progress  
- ensuring accountability  

This suggests an opportunity to strengthen a workflow system that helps teams:
- assign ownership  
- track status  
- ensure completion  

This could improve operational efficiency.

### 4.2 Analytics & Reporting

Repeated patterns include:
- trend analysis  
- cross-site comparison  
- historical data usage  

This suggests an opportunity to build dashboards that help teams:
- understand trends  
- compare performance  
- make data-driven decisions  

### 4.3 Operational Monitoring Beyond Safety

A large portion of use cases relate to general monitoring, not strictly safety.

This suggests the platform could expand into:
- productivity tracking  
- process monitoring  
- operational insights  

This would increase the product’s value beyond safety use cases.

## 5. Recommendation

The main issue is inconsistent and fragmented labeling.

A practical improvement would be to:
- Define a small set of standard categories  
- Map extracted labels into these categories using simple rules  
- Optionally add a confidence threshold or human review for unclear cases  

This would make the output more consistent and easier to use.

## 6. Conclusion

The extraction captures useful signals, but the output is noisy and inconsistent.

After grouping similar labels, clear patterns emerge around:
- monitoring  
- workflow management  
- analytics  

These patterns highlight opportunities to expand beyond safety into broader operational use cases.
