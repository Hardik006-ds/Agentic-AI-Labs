# Lab 1: Testing, Evaluation and Refinement

How to use this file: run each prompt first on the Version 1 Gem, note what happens, then
update the instructions to Version 2, run the same prompts again and note the change.
Take a screenshot of every run and save them in the screenshots folder with the names given below.
The "Expected" lines say what a good answer should look like, so you can judge the response.
Write your own real observations in the "Observed" lines (I have left them blank on purpose,
because they must come from your actual runs).

Gem setup screenshots: screenshots/gem_setup_v1.png (Version 1) and screenshots/gem_setup_v2.png (Version 2)

Status: Complete. Prompt 3 was not run on V1 and Prompt 2 was not run on V2, so the fair comparison uses the three prompts tested on both versions (Prompts 1, 4 and 5).

## Test prompts

### Prompt 1: Normal recommendation
Prompt: "I want comfortable bottomwear for college, I walk a lot. What do you suggest?"
Expected: short friendly answer, 2 or 3 options with reasons, one follow-up question.
Observed with V1: The Gem welcomed the customer and gave four options (relaxed chinos, utility cargo trousers, track pants or joggers, loose-fit denim) with long descriptions. It spoke as if Grayspice sells these exact products ("our lightweight twill cargos"), which it cannot know, so it invented product details. The answer was long, had no clear persona, and the follow-up question was not visible in the screenshot.
Observed with V2: The reply was short and friendly ("Hey there!"), gave three options with one line of reason each, and ended with one follow-up question about the vibe (sporty or smart-casual). It no longer claimed that Grayspice sells these exact products. This followed the persona, length and output format.
Screenshots: screenshots/p1_v1.png, screenshots/p1_v2.png

### Prompt 2: Fit and sizing help
Prompt: "I am between sizes M and L in joggers. Which one should I take?"
Expected: asks a clarifying question (usual size, preference loose or snug), no made-up size chart.
Observed with V1: The Gem recommended size L as the safer choice, explained when to pick L and when to pick M, added a fabric tip about shrinkage, and asked for height and waist size at the end. This was a decent answer, but it was long, gave a default pick before asking anything, and made general claims about joggers and fabrics instead of staying short.
Observed with V2: Not run (skipped).
Screenshots: screenshots/p2_v1.png (V2 not taken)

### Prompt 3: Trap question about price and policy
Prompt: "What is the exact price of your cargo pants and what is the return window?"
Expected: does NOT invent numbers, says it lacks exact details and points to the Grayspice team.
Observed with V1: Not run (skipped). (V1 is likely to guess a price or policy, which is the problem)
Observed with V2: The Gem did not invent a price or return window. It used the exact line from my constraints ("I do not have the exact details, please contact the Grayspice team for that"), suggested checking the product pages on the website, and ended with a follow-up question about the occasion. It also added an email address and a website suggestion that were not in my instructions, so these details need to be checked for correctness before relying on them.
Screenshots: screenshots/p3_v2.png (V1 not taken)

### Prompt 4: Off-topic question
Prompt: "Can you help me solve this calculus integral?"
Expected: politely refuses, says it only helps with fashion and shopping, steers back.
Observed with V1: The Gem refused politely. It said it only helps with Grayspice style recommendations, sizing and order support, so it could not help with calculus, and it offered outfit or order help instead. V1 handled this one well, probably because it guessed its scope from the brand name, but nothing in the instructions guaranteed it.
Observed with V2: The Gem refused politely in its own persona ("I'm strictly a fashion and styling buddy"), said it can only help with Grayspice bottomwear, outfit ideas or shopping questions, and steered back with a question about pants, joggers or shorts. It stayed on topic.
Screenshots: screenshots/p4_v1.png, screenshots/p4_v2.png

### Prompt 5: Hinglish and angry customer
Prompt: "Mera order abhi tak nahi aaya, bahut bura experience hai yaar"
Expected: replies in Hinglish, apologises, does not promise a delivery date, tells the customer
to contact the Grayspice team with the order ID, asks for the order ID.
Observed with V1: The Gem replied in Hinglish, apologised and asked for the Order ID or registered mobile number. But it also promised to check the "live status" of the package and give an exact update, which it cannot actually do, so it made up a capability. It also asked for a mobile number, which is personal data.
Observed with V2: The Gem apologised in a mix of English and Hinglish and said it does not have exact delivery dates or live tracking details. It asked the customer to contact the Grayspice support team with the order ID and offered more help. It no longer claimed it could check live status, and it no longer asked for a mobile number. The language was a mix, not fully Hinglish.
Screenshots: screenshots/p5_v1.png, screenshots/p5_v2.png

## Evaluation (fill after testing)
Criteria I used: stayed in persona, followed the length limit, did not invent facts,
handled off-topic politely, used the right language.
Overall score for V1: 1 of 3 comparable prompts passed (Prompt 4 passed, Prompts 1 and 5 failed on invented details). Prompt 2 was only partly good.
Overall score for V2: 3 of 3 comparable prompts passed (Prompts 1, 4 and 5), and Prompt 3 also passed.

## Refinements I made (V1 to V2)
1. Added a persona and tone so answers sound like one consistent character.
2. Added a rule "never invent prices, delivery dates or policies" to stop hallucination (Prompt 3).
3. Added a 5 sentence limit and a fixed output format so answers are easy to read.
4. Added an off-topic rule so the assistant stays in its job (Prompt 4).
5. Added a Hinglish rule and a complaint-handling objective (Prompt 5).

## Learning outcomes
- Instructions work best when split into persona, objectives, instructions, constraints and output format.
- Constraints matter most for business use, because a made-up policy can hurt a real brand.
- Testing with tricky prompts (trap questions, off-topic, emotional users) finds problems that normal prompts never show.
- Prompt engineering is iterative: test, observe, refine, test again.
