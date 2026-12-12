# Lab 5 Reflection (draft: reword in your own words)

**1. Why did you choose this application?**
I run a D2C clothing brand and returns are a real cost for us. The same orders dataset I used in Labs 3 and 4 shows clear patterns, for example size 36 is returned much more than other sizes, so a team of agents has something real to analyse.

**2. How did you design the agent roles?**
Each agent has one job. The Return Analyst finds patterns, the Size Advisor suggests actions, the Message Writer writes the final plan and customer message, and the Reviewer checks quality. Narrow roles with clear rules gave better answers than one agent doing everything.

**3. How does the group chat work?**
I used AutoGen's SelectorGroupChat with a custom rule for the speaking order, so it is predictable and does not spend API calls on choosing the speaker. All agents see the full conversation. The order is Analyst, Advisor, Writer, Reviewer, and if the Reviewer asks for changes the Writer goes again.

**4. How did you control termination?**
Two conditions: the Reviewer writes APPROVE_PLAN, or 12 messages are reached. This prevents endless conversations and unnecessary API use. In Test 5 I set a limit of 4 to show the limit working.

**5. How did you reduce wrong or invented information?**
Python calculates all numbers and gives the agents a data brief, and they are told to use only those numbers. The Reviewer also checks that numbers match and that nothing like a discount or policy is invented.

**6. What challenges did you face?**
Write your real experience after running it. Possible points: choosing between AutoGen's older and newer versions, making Groq work with AutoGen (it needed a description of the model's abilities), making the Reviewer strict enough to ask for a revision, and agents being too wordy until I added word limits.

**7. What did you observe about the communication between agents?**
Fill this in from your logs: for example, whether the Reviewer asked for a revision, whether the Writer fixed the points, and whether the numbers stayed correct.

**8. How would you improve the system?**
Add a tool so an agent can query the data itself, add a human approval step before sending customer messages, connect it to the Lab 3 API, and add an agent that estimates the savings from fewer returns.
