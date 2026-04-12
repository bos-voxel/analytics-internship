# Voxel take home memo

I analyzed all call files. 92 had at least one extracted use case. On the non safety side, the extractor gave me 231 rows, but almost every row came with its own label, so the raw output was much noisier than it looked at first pass. My main takeaway is that there is real adjacent signal here, but the extraction output is not something I would rank directly without cleanup.

To make it usable i grouped the non safety rows into a smaller set of buckets:-

  Workflow, reporting, and adoption:- 93 rows across 46 calls. I treated this as real demand, but mostly as the layer that helps customers actually use the product.
  Operations monitoring and flow:- 50 rows across 33 calls. This looked like the strongest adjacent product signal.
  Platform rollout and integration:- 27 rows across 18 calls. I mostly treated this as implementation or buying process noise.
  Security, shrink, and liability:- 25 rows across 20 calls. This also looked like a real adjacent opportunity.
  Quality / food safety / product condition:- 9 rows across 9 calls. Interesting, but not strong enough to make the top three.
  Other / unclear and commercial noise:- the remaining rows. I kept these out of the ranking unless they clearly connected to a broader pattern.

The cleanest recurring non safety theme was operations monitoring. I counted 50 rows across 33 calls that all reduce to the same basic ideas:-  use existing cameras to monitor doors, parking or dwell, congestion, equipment anomalies, and turnaround time. The labels vary a lot, but the underlying ask is pretty consistent. Mason Line Supply asked about door open thresholds during active loading and gave a concrete example where a door may need to stay open for 15 to 30 minutes while freight is being worked with the dock plate up. Voxel Grit Stack Operations said trailer detention and turnaround time were "critical." Orion Forge talked about conveyor obstruction alerts and using video to review what happened before a jam. My confidence here is high because the same theme shows up in different environments and does not depend on one customer's odd workflow.

The second theme was workflow, reporting, and accountability. This was the biggest bucket in the cleaned view at 93 rows across 46 calls. I do not think this is a standalone adjacent market in the same way operations monitoring or shrink/liability might be. I think it is the clearest adjacent product need around the core offering. A better read is that customers want a way to turn detections into action as follows:- assign one owner, track due dates, export views for leadership, see whether sites are actually using the product, and send summaries to people who are not going to log in every day. South Track Dynamics asked for an executive dashboard, exports, and action tracking, and specifically wanted a single owner plus due dates on follow up items. Gray Connect wanted usage reporting and email summaries because some stakeholders were not logging in; in one example they said they only had dozens of platform logins in January and one stakeholder had not logged in at all. Ember Transit Logistics wanted supervisor training tied to actual usage. My confidence here is medium high. The demand is clearly real, but I see it as an enablement layer that affects adoption and expansion, not as a separate market.

The third theme was security / shrink / liability. I count 25 rows across 20 calls. This bucket is more mixed, but the underlying pain is still pretty coherent reduce loss and give the customer better evidence when something goes wrong. Legacy Drive Fabrication said the right footage can "save me a million dollars" in a customer incident case. Harbor Harbor Supply talked about shrink from PIT impacts damaging product. Kodiak Point wanted time based restricted area monitoring after hours. Orion Forge and Signal Grid both brought up retail liability use cases. My confidence here is medium. The pain sounds real, but the use cases are less uniform than the operations examples.

I would keep quality / food safety / product condition monitoring on the watchlist, but I would not put it in the top three yet. It only showed up in 9 calls. That is enough to say it is interesting, not enough to say it is one of the main stories in this dataset. My confidence there is low medium.

## How much should Voxel trust the current extraction output?

Not that much without cleanup. Four issues that mattered most are:-

1. The label space is almost completely unnormalized. There are 231 non safety rows and 228 unique non safety labels. Safety is similar 471 rows and 459 unique labels. That makes raw counts misleading, because the same idea is often expressed as a new label instead of being grouped.
2. The safety / non safety boundary is noisy. In 24 calls, the exact same label appears in both buckets. Examples include `Action tracking and accountability for safety interventions`, `Door open/propped duration monitoring`, and `Driver exoneration using video evidence after a crash`.
3. A lot of extracted rows are not clean customer problems. In my normalized view, 148 of the 231 non safety rows (about 64%) are better described as feature requests, rollout process, commercial/admin chatter, or noise. Examples include `Hot desk booking and seat allocation`, `Update contracts to reflect new leadership and stakeholders`, and `Automated global regulation monitoring for customs services`.
4. The call context itself is often weak signal. 133 of the 231 non safety rows (about 58%) come from titles that look like training, demo, intro, sync, follow up, or deployment conversations rather than pure discovery. That does not make them useless, but it does mean the output is mixing market demand with platform walkthroughs and account management talk.

So my short answer is:- use the dataset to find patterns after cleanup, but do not trust the raw labels for ranking opportunities. The extractor often turns a local account detail into what looks like a market signal. Contract cleanup, hot desk booking, or one customer's export preference may matter for that account, but they should not carry the same weight as repeated asks around doors, dwell, shrink, or claims.

## Product / GTM implications

If I were in Voxel team, I would use this analysis to support three practical decisions:-

1. Product:- operations monitoring looks like a real adjacent expansion path, especially configurable thresholds, zones, and dwell logic. The repeated asks are not futuristic. They are mostly about reliable monitoring of operational bottlenecks.
2. GTM:- security / shrink / liability should be tested with the right buyers instead of staying in a generic "non safety" bucket. The calls point to retail risk, claims, AP, and loss prevention stakeholders.
3. Product + customer success:- the workflow/reporting asks matter because they affect adoption. I would treat this as enablement for the core product, not as a separate market bet. Customers are repeatedly saying they need ownership, reminders, exports, and simple summaries if the detections are going to get used.

## One practical workflow improvement

Add one review step before anything gets counted at the use case level, I would have the extraction pipeline classify each row into one of four types first:-

  customer problem
  adjacent feature request
  deployment / buying process discussion
  noise / out of scope

Only the first category should feed the opportunity rollup. Then normalize those rows into a small controlled taxonomy like operations monitoring, security/loss/liability, quality/compliance, and safety core. Any row that introduces a new label, lands in both safety and non safety, or comes from a weak context call should go to human review. That is a much smaller queue than manually reading everything, and I think it would make the output a lot more trustworthy.
