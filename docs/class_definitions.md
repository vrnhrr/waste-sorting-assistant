# Class definitions (owner: Anika)

## Objective and intended users

The Smart Waste-Sorting Assistant is an educational image-classification prototype for Vilnius residents, students and households. It recommends a disposal route for one identifiable waste item in an uploaded photograph. It is not a substitute for local waste rules or expert advice.

## Cost of a wrong answer

Sending recyclable material to residual waste reduces recovery; sending contaminated material to recycling can contaminate the stream. Incorrect disposal of batteries, electrical equipment or hazardous items may cause environmental or safety risks. The application must abstain when confidence is insufficient or the item is out of scope. An image alone cannot reliably establish composition, contamination or hazardous contents.

## Classes (model output order)

### 0 — paper
Clean, dry recyclable paper and cardboard, such as newspapers, cartons, paper bags and uncoated paper packaging. Crumpling alone does not make paper unsuitable. A pizza box's clean cardboard may be recyclable, but greasy or food-contaminated sections need different disposal. Do not treat laminated cups, wet wipes or kitchen towels as ordinary paper recycling.

### 1 — plastic
Identifiable plastic packaging, such as empty bottles, films, bags and food containers. For this eight-class project, clearly identifiable composite packaging intended for the yellow packaging container (e.g. plastic-lined takeaway cups and drink cartons) is mapped to plastic as an explicit labeling convention. Non-packaging plastic items, such as some toys or toothbrushes, are not automatically recyclable packaging. Deposit-eligible containers should be returned through the deposit system.

### 2 — metal
Identifiable recyclable metal packaging, including aluminium drinks cans, steel food tins and metal lids. Plastic and metal are distinct model classes but ordinarily share the yellow packaging collection stream. Do not classify electronics, batteries, hazardous containers or large metal equipment solely by visible metal. Deposit-eligible cans may be returned through the deposit system.

### 3 — glass
Ordinary glass packaging such as empty bottles and jars. Mirrors, ceramics, window glass, light bulbs and other special glass products are not ordinary glass-packaging examples and may need a dedicated collection route. Deposit-eligible bottles should be returned through the deposit system.

### 4 — electronics
Discarded electrical or electronic items such as chargers, cables and small devices; batteries are mapped to this class for the project but require appropriate dedicated battery collection rather than ordinary packaging or residual bins. Do not handle damaged batteries or hazardous electrical equipment to obtain photographs.

### 5 — organic
Unpackaged food scraps, fruit and vegetable peelings, coffee grounds, tea bags and suitable biodegradable kitchen waste. Vilnius food-waste guidance also accepts kitchen paper towels and napkins. Remove non-organic packaging; chemically treated paper, liquids and hazardous material are excluded. Follow the local food-waste collection arrangement.

### 6 — municipal
Identifiable residual household waste that is not suitable for the supported packaging, organic or dedicated electronic streams. Examples include used hygiene items and clearly non-recyclable small household waste. This is not a catch-all for unknown mixed waste, hazardous waste or unclear materials. If contamination or the primary item cannot be established, place the image in review.

### 7 — other (reject class)
Photographs of non-waste objects, irrelevant scenes or items outside the supported categories. These teach the model to reject unsuitable inputs. Ambiguous waste photographs are reviewed separately; they do not automatically become reject-class training examples. The app should abstain on low-confidence predictions as well as predictions of other.

## Annotation rules

- Use the clearly identifiable primary item and local disposal route, not the bin color or background alone.
- Keep ambiguous items in Uncertain_Review until a reliable label is established; separate mixed, out-of-scope and unsuitable images.
- A category prediction is not proof that an item is safe to put into a specific bin. Local collection rules, material, cleanliness and deposit eligibility matter.
- The class list is a project-specific taxonomy, not an exhaustive map of all municipal waste streams. The same class order must be used for training, evaluation and deployment.

## References

- [Žaliasis taškas — Correct Sorting Guide](https://www.zaliasistaskas.lt/en/correct-sorting-memo/)
- [Vilnius food waste sorting guidance](https://atliekuetiketas.lt/en/)
- [Green Vilnius — Food waste](https://zaliasvilnius.lt/en/zaliosios-temos/food-waste/)
