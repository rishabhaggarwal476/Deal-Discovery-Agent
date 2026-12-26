# Investment scoring

Seven criteria, each rated 0 to 5. The workspace does the arithmetic. You supply ratings B to G and a written reason for each.

| | Criterion | Weight | Who rates |
|---|---|---:|---|
| A | Mandate alignment | 15 | Calculated from geography, sector and stage |
| B | Founder-market fit and team | 20 | You |
| C | Technology and defensibility | 20 | You |
| D | Market and venture-scale potential | 15 | You |
| E | Validation and traction | 15 | You |
| F | Economics and capital efficiency | 10 | You |
| G | Timing and accessibility | 5 | You |

## Rating scale

| Rating | Meaning |
|---|---|
| 5 | Exceptional, shown by independent evidence |
| 4 | Strong, with specific evidence |
| 3 | Reasonable, or strong but only on the company's word |
| 2 | Weak or early |
| 1 | Clear problem |
| 0 | Evidence against. Never use 0 for "not found" |
| Blank | Unknown |

**Cap on company claims.** If the only evidence is the company's own statement, C and E go no higher than 3. A pitch deck, a founder interview and a press release are all company statements.

## Arithmetic

- Points = rating ÷ 5 × weight
- **Score** = points ÷ weight of the criteria you could rate × 100
- **Coverage** = weight rated ÷ total weight
- **Points earned** = points ÷ total weight × 100. This is the lowest plausible score. Sort by it, so thinly researched companies do not rise to the top
- **Highest plausible** = points earned + everything unknown rated 5

Coverage is about how much you know. Evidence confidence is about how good the sources are. Report both.

## Recommendation

| Score | Label |
|---|---|
| Any, coverage under 40% | Insufficient evidence |
| 75 or more, coverage under 70% | High Potential, Limited Information |
| 85 or more | Priority partner review |
| 75 to 84 | Strong candidate for a founder conversation |
| 65 to 74 | Further research required |
| 50 to 64 | Monitor |
| Under 50 | Low current priority |

A label is advice on where to spend time. It is not an approval.

## What to weigh in each sector

- **Enterprise AI:** workflow importance, customer return, retention, data rights, integrations, running cost, competitive threats
- **Robotics and manufacturing:** reliability, payback, deployments, production at volume, repeat orders, import substitution, exports
- **Semiconductors and photonics:** technical maturity, customer qualification, intellectual property, design wins, time to sales, manufacturing partners, capital
- **Advanced energy:** regulation, customer concentration, qualification time, capital, policy dependence, partners
- **Healthcare:** clinical relevance, validation, regulatory progress, readiness to sell, intellectual property, adoption, capital

## Write for every company

Investment thesis, why now, strongest reason to meet, strongest reason to pass, one critical question, three founder questions, next action. One or two short sentences each. The reason to pass must be a real one.

## Changes over time

Give new ratings only when the evidence changed. The merge keeps every earlier score. The investor's own rating is separate and lives in `reviews`; never blend the two.
