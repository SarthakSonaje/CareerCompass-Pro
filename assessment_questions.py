"""Original question bank for the academic CareerCompass skill check.
Each item has a best answer, three alternatives and an explanatory note.
The UI shuffles alternatives; these items measure limited knowledge or judgement,
not validated aptitude, personality, or professional proficiency.
"""
from dataclasses import dataclass
from careers import SKILLS

@dataclass(frozen=True)
class Question:
    id: str
    skill: str
    level: int
    prompt: str
    answer: str
    distractors: tuple[str, str, str]
    explanation: str

# Difficulty levels: 1 = foundational, 2 = applied, 3 = more challenging.
# For each line: level | prompt | best answer | 3 alternatives | explanation
RAW = {
"Python": """
1|What does print(5 + 3) display?|8|53|5 + 3|An error|Adding two integers produces the integer 8.
1|Which Python collection stores key-value pairs?|Dictionary|List|Tuple|Set|Dictionaries associate keys with values.
2|What does len([10, 20, 30]) return?|3|30|60|2|len counts the three elements in the list.
2|Which expression checks whether an integer n is even?|n % 2 == 0|n / 2 == 0|n * 2 == 0|n == 2|The remainder after division by 2 is zero for even integers.
3|A function returns inside the first iteration of a loop. Why does it process only one item?|return exits the entire function|The loop always skips its last item|Lists cannot be iterated inside functions|The return value is automatically a list|A return statement ends the function immediately, including any active loop.
3|The program calculates average = total / count. Which input needs special handling?|count is zero|total is a negative number|count is one|total and count are equal|Division by zero raises an exception; handle an empty collection first.
""",
"Mathematics": """
1|What is 15% of 200?|30|15|20|35|0.15 multiplied by 200 equals 30.
1|Solve 3x + 2 = 14.|4|3|6|12|Subtract 2, then divide 12 by 3.
2|What is the mean of 4, 6, 8 and 10?|7|6|8|28|Their sum is 28; dividing by 4 gives 7.
2|A price increases from 80 to 100. What is its percentage increase?|25%|20%|80%|125%|The increase of 20 is divided by the original 80.
3|Two independent events have probabilities 0.5 and 0.4. What is the probability that both occur?|0.20|0.90|0.45|0.10|For independent events the joint probability is the product.
3|A rectangle has perimeter 30 and length 9. What is its area?|54|45|60|81|The width is 15 minus 9, or 6, giving area 54.
""",
"Logic": """
1|What is the next number: 2, 4, 8, 16?|32|18|24|30|Each term is double the previous term.
1|All squares are rectangles. A shape is a square. What follows?|It is a rectangle|It is a circle|Every rectangle is a square|Its area is 4|The stated class inclusion guarantees the shape is a rectangle.
2|A task takes place after B but before C. Which ordering satisfies this?|B, A, C|A, B, C|C, A, B|B, C, A|B precedes A and A precedes C.
2|If a lamp turns on only when both switches are on, which combination lights it?|Both on|Only first on|Only second on|Both off|The rule is a logical AND.
3|Exactly one of A and B is true. B is false. What can be concluded?|A is true|A is false|Both are true|A cannot be determined|Exactly one being true leaves A as the true statement.
3|Every approved request has a signature. A request lacks a signature. What follows from the rule?|It is not approved|It is approved|It was submitted late|It has two signatures|Contrapositive: a missing necessary condition rules out approval.
""",
"Communication": """
1|A teammate did not understand your instructions. What is the best first step?|Ask which part was unclear|Repeat the exact words louder|Assume they were not listening|Send unrelated notes|A clarifying question helps identify the misunderstanding.
1|Which message is clearest when arranging a meeting?|Let's meet at 2 pm in Room 4 on Tuesday.|Let's meet sometime soon.|We should talk there later.|The meeting is probably happening.|Specific time, place and date reduce ambiguity.
2|Two team members disagree about a task. Which response is most constructive?|Summarize both views and agree on a next step|Choose a side before hearing details|Avoid discussing the issue|Ask each to repeat their position without responding|Acknowledging both positions supports joint problem solving.
2|You are presenting a complex idea to beginners. What is the best approach?|Use a simple example and check understanding|Start with specialist terminology|Read every definition in full|Assume silence means understanding|Accessible examples and feedback improve comprehension.
3|A report contains important findings and technical details. How should you present it to a busy manager?|Lead with the decision-relevant summary and offer supporting details|Begin with every raw measurement|Omit all limitations|Use only graphs without explaining them|A concise summary with supporting context matches the audience's needs.
3|Feedback says your message sounded abrupt. What is the most productive response?|Ask for an example and revise the wording|Defend every sentence immediately|Avoid writing future messages|Assume the feedback was about someone else|Specific feedback allows a clear and actionable revision.
""",
"Creativity": """
1|What is a useful starting point when designing something new?|Generate several possible ideas before selecting one|Use the first idea without comparing|Copy an unrelated solution exactly|Reject all unfamiliar suggestions|Exploring alternatives encourages original solutions.
1|What helps improve an early design concept?|Feedback and revision|Avoiding all feedback|Making no changes after the first draft|Choosing colours before understanding the purpose|Iteration helps improve the fit of a concept.
2|A poster's message is hard to read. What is a creative yet useful response?|Try a clearer layout and test it with readers|Add more decorative images|Remove the main message|Keep the same design and change its file name|Creativity includes solving communication problems.
2|A team has limited materials for a prototype. What is most useful?|List the constraints and explore alternative materials|Wait indefinitely for ideal materials|Ignore every constraint|Build without a clear purpose|Constraints can guide workable alternative ideas.
3|You have three different concepts for the same user need. What is the best next step?|Prototype each briefly and compare against user needs|Choose the most complex concept automatically|Combine every feature without testing|Choose randomly before defining criteria|Testing concepts against criteria supports creative decisions.
3|A design works for experts but confuses beginners. What improvement approach is strongest?|Observe beginners, generate alternatives, and test a simpler interaction|Add an expert-only menu|Remove all explanations|Assume users should learn the existing design|Creative solutions should respond to observed user needs.
""",
"Data analysis": """
1|Which chart is usually clearest for comparing counts across categories?|Bar chart|Scatter plot without categories|Map without locations|A paragraph of unrelated text|Bars make categorical values easy to compare.
1|A table lists values 12, 18, 9 and 25. Which is highest?|25|18|12|9|25 is the largest value.
2|A dataset contains identical duplicate records accidentally. What should happen before analysis?|Check their origin and remove confirmed accidental duplicates|Delete all records with repeated values|Replace every value with zero|Ignore duplicate records in every case|Verify duplication rather than deleting legitimately repeated observations.
2|The values 2, 3, 3, 4, 50 include an extreme outlier. Which measure best describes the typical central value?|Median|Maximum|Range|Sum|The median of 3 is less affected by the extreme value.
3|A dataset shows two variables moving together. What is a justified conclusion?|They are associated, but causation needs more evidence|One necessarily causes the other|Both variables must be identical|The relationship is always accidental|Correlation alone does not establish causation.
3|A model performs well on the training data but poorly on unseen data. Which issue is most likely?|Overfitting|Perfect generalization|Missing chart labels|An arithmetic mean error|The model may have learned patterns specific to training data.
""",
"Web development": """
1|Which language defines the structure of a web page?|HTML|CSS|SQL|Python package metadata|HTML provides the page's document structure.
1|Which technology primarily controls visual styling of HTML elements?|CSS|SQL|JSON|HTTP|CSS specifies appearance and layout.
2|A website needs to work on mobile and desktop. What is the best approach?|Responsive layouts with flexible widths|Fixed width wider than every phone|Duplicate the same page for each screen pixel|Disable zoom on all devices|Responsive layouts adapt to available space.
2|A form's required field is empty. What should the interface do?|Show a clear validation message near the field|Pretend submission succeeded|Clear every other field|Close the page silently|Clear validation helps users correct mistakes without losing work.
3|Which practice helps a page remain usable with keyboard navigation?|Use semantic controls with visible focus|Use unlabeled decorative elements as every control|Remove all focus indicators|Require a mouse for every action|Semantic controls and focus indicators support keyboard users.
3|A page loads slowly because of large photos. Which improvement is most appropriate?|Compress and size images appropriately|Increase every image resolution|Add duplicate copies of each image|Disable all text rendering|Optimized assets reduce network transfer and load time.
""",
"Networking": """
1|What does a router typically do?|Forwards data between networks|Edits image files|Stores spreadsheet formulas|Formats printed documents|Routers direct packets between networks.
1|What is the purpose of DNS?|Translate domain names into network addresses|Compress photographs|Calculate passwords|Create HTML headings|DNS resolves names to records such as IP addresses.
2|Two devices can communicate locally but cannot reach websites. Which is worth checking?|The network's internet gateway and DNS settings|Their wallpaper settings|The font used on the desktop|Their document names|Local communication does not guarantee gateway or name resolution works.
2|Which protocol provides reliable, ordered delivery of a stream of data?|TCP|UDP|JPEG|CSS|TCP provides reliable ordering and retransmission.
3|A connection has high latency but good bandwidth. What is likely?|Interactive requests may still feel slow|Every file must transfer at zero speed|Latency and bandwidth are identical|The connection cannot carry packets|Delay and maximum throughput are different properties.
3|Why can a wired connection be more stable in a busy wireless environment?|It avoids many sources of radio interference|It guarantees unlimited bandwidth|It removes the need for network addresses|It makes every internet server local|Wired links are not subject to the same radio contention and interference.
""",
"SQL": """
1|Which SQL statement retrieves rows from a table?|SELECT|DELETE|DROP|INSERT|SELECT queries data.
1|Which clause filters rows by a condition?|WHERE|ORDER BY|CREATE TABLE|INSERT INTO|WHERE filters records that satisfy a condition.
2|Which function counts rows in a query result?|COUNT(*)|SUM(*)|AVG(*)|SORT(*)|COUNT(*) counts rows, including rows with null column values.
2|Which clause groups records so a total can be calculated per category?|GROUP BY|ORDER BY|LIMIT|DISTINCT only|GROUP BY organizes rows for aggregate calculations.
3|Which join keeps all rows from the left table even if no right match exists?|LEFT JOIN|INNER JOIN|CROSS JOIN|RIGHT JOIN|A left join preserves all left-side records.
3|Why can a database use an index on a frequently searched column?|To speed up some lookups|To make all queries identical|To permanently delete duplicate records|To remove the need for storage|Indexes help locate matching rows without scanning every row, depending on the query.
""",
"Cloud": """
1|What is a common benefit of cloud computing?|Access to computing resources over a network|All services work without any electricity|Every service is always free|Computers no longer need software|Cloud computing provides remotely accessible resources.
1|Which service stores files online for later retrieval?|Cloud object storage|A local keyboard|A text font|A CPU fan|Object storage holds data objects accessible over a network.
2|A website receives more traffic during exams. What cloud feature may help handle this?|Scaling resources to match demand|Changing the website title|Deleting its database|Using a larger logo|Scaling can increase available capacity.
2|Why should an application keep configuration separate from source code?|To manage environment-specific settings more safely|To eliminate all testing|To avoid using files|To change programming languages automatically|Separate configuration supports different environments and avoids embedding sensitive values.
3|A cloud service fails in one location. What design can improve resilience?|Replicate critical services across independent failure domains|Keep every backup on the failed machine|Disable monitoring|Depend on a single component for every task|Independent failure domains reduce shared points of failure.
3|An application processes jobs that can wait a short time. Which architecture can smooth sudden demand?|A queue with workers processing jobs|A single synchronous request for every job|Posting jobs as unstructured notes|Rebuilding the whole app per job|Queues decouple workload arrival from processing capacity.
""",
"Scientific reasoning": """
1|What is a hypothesis?|A testable proposed explanation|A guaranteed final conclusion|An unrelated opinion|A list of measurements only|A hypothesis makes a claim that can be tested.
1|Why repeat an experiment?|Check consistency of results|Ensure every result is identical by definition|Avoid recording observations|Prove a preferred answer regardless of results|Replication helps evaluate reliability.
2|When testing how light affects plant growth, what should be held similar?|Other relevant conditions such as water and soil|The observed growth outcome|The light level being tested|The intended conclusion|Controlling other variables helps isolate the light effect.
2|What should happen if evidence contradicts a hypothesis?|Revise or reconsider it based on evidence|Discard evidence automatically|Claim the hypothesis was proven|Stop recording data permanently|Scientific explanations should respond to evidence.
3|A group receiving a treatment improves, but there is no comparison group. What is a limitation?|Other explanations for improvement cannot be ruled out well|The treatment is guaranteed effective|All participants necessarily had identical outcomes|No observation can be recorded|Without a comparison, alternative explanations are harder to distinguish.
3|Measurements differ slightly on repeated trials. What is the best reporting approach?|Report the variation and describe the measurement method|Report only the value closest to expectations|Hide every repeated measurement|Replace differences with an invented value|Variation and method help readers judge uncertainty.
""",
"Biology": """
1|Which cell structure contains most genetic material in typical animal cells?|Nucleus|Cell membrane|Ribosome|Cytoplasm only|The nucleus contains most of an animal cell's DNA.
1|What is the primary role of photosynthesis in plants?|Convert light energy into chemical energy|Break bones into minerals|Produce sunlight|Remove all water from soil|Photosynthesis stores energy in organic compounds using light.
2|How do red blood cells mainly help the body?|Transport oxygen|Produce digestive enzymes|Create bone tissue|Transmit nerve signals|Red blood cells use hemoglobin to carry oxygen.
2|What is a major role of enzymes in cells?|Speed up biochemical reactions|Store all genetic instructions|Replace cell membranes|Make every reaction irreversible|Enzymes catalyze reactions without being consumed in the overall process.
3|Why can variation within a population matter during environmental change?|Some individuals may have traits better suited to new conditions|Every individual will necessarily adapt equally|Variation stops reproduction|It guarantees all species survive|Heritable variation can influence survival and reproduction.
3|Why is a control group useful in a biological experiment?|It provides a reference for comparison|It prevents all measurement variation|It replaces the experimental group|It guarantees the hypothesis is correct|A comparator helps assess the effect of the variable being tested.
""",
"Mechanical design": """
1|Which simple machine uses a rigid bar pivoting around a fulcrum?|Lever|Pulley|Wedge|Screw|A lever pivots around a fulcrum to transmit force.
1|What does a gear pair commonly transmit?|Rotational motion and torque|Light intensity|Chemical composition|Electrical charge only|Meshing gears transfer rotational movement and torque.
2|A rotating shaft rubs against its support. Which component commonly reduces friction and supports the shaft?|Bearing|Decorative cover|Flat ruler|Electrical fuse|Bearings support loads while reducing friction in motion.
2|Why is a scale drawing useful before making a model?|It helps communicate dimensions and fit|It guarantees the final material never breaks|It replaces testing completely|It removes the need to measure|A dimensional drawing supports planning and communication.
3|A mechanism requires lower speed and greater output torque with idealized gear losses ignored. What gear arrangement usually helps?|A smaller driving gear turning a larger driven gear|A larger driver turning a smaller driven gear|Equal-size gears only|Disconnected gears|Gear reduction trades output speed for torque.
3|A prototype repeatedly fails near a sharp internal corner under load. What should be investigated?|Stress concentration and possible geometry changes|Its label font|Its packaging colour|Its file name|Sharp corners can concentrate stress; engineering review can assess the geometry.
""",
"Spatial thinking": """
1|A square is rotated 90 degrees about its center. What happens to its overall outline?|It matches the original outline|It becomes a triangle|Its area doubles|It becomes a circle|A square has 90-degree rotational symmetry.
1|How many faces does a cube have?|6|4|8|12|A cube has six square faces.
2|A floor plan is drawn at 1:100 scale. A line is 3 cm on paper. What real length does it represent?|3 m|30 cm|300 m|0.03 m|3 cm multiplied by 100 is 300 cm or 3 m.
2|Which view of an ordinary vertical cylinder looking straight down shows its top outline?|Circle|Triangle|Rectangle|Hexagon|The circular top is seen from above.
3|A cube is made from 27 equal small cubes in a 3 by 3 by 3 grid. How many small cubes lie completely inside with no outer face exposed?|1|8|6|9|Only the single cube at the center is fully enclosed.
3|You face north, turn right, then turn right again. Which direction do you face?|South|East|West|North|Two right quarter-turns form a 180-degree turn.
""",
"Writing": """
1|Which sentence is most concise and clear?|The meeting starts at nine.|The meeting is in the process of being started at nine.|Regarding the meeting, it starts at the hour of nine.|The meeting starts, and it starts at nine.|Clear wording communicates the key information directly.
1|What is the purpose of a topic sentence?|Introduce the main idea of a paragraph|List every reference in the article|Replace punctuation|Repeat the conclusion word for word|A topic sentence provides the paragraph's focus.
2|When summarizing a source, what is the best practice?|Express the key idea in your own words and credit the source|Copy every paragraph without attribution|Add facts the source never mentioned|Change only the title|Accurate paraphrasing and attribution preserve integrity.
2|Which sentence has correct subject-verb agreement?|The students are ready.|The students is ready.|The student are ready.|The students am ready.|Plural students takes the plural verb are.
3|An argument includes a strong claim but no supporting evidence. What revision is best?|Add relevant evidence and explain its connection to the claim|Repeat the claim more often|Use longer words only|Delete every example|Evidence and reasoning make an argument persuasive.
3|A paragraph jumps between unrelated ideas. What revision most improves coherence?|Group related ideas and add logical transitions|Expand every sentence equally|Remove all paragraph breaks|Change the font but keep the order|Organization and transitions help readers follow reasoning.
""",
"Teaching": """
1|How can a teacher check whether learners understood an explanation?|Ask them to explain or apply the idea|Assume quiet students understood|End immediately after explaining|Repeat the title only|Learners' responses provide evidence of understanding.
1|What is a useful learning objective?|Identify and compare two examples of a concept|Be vaguely better at everything|Finish the textbook without checking understanding|Listen without asking questions|A specific observable objective supports planning and feedback.
2|A learner makes the same mistake repeatedly. What is a constructive response?|Identify the misunderstanding and use a simpler example|Give the same explanation without change|Stop giving feedback|Assume the learner cannot improve|Targeted explanations address the actual misconception.
2|A class has learners at different starting levels. What is a useful strategy?|Offer support and extensions appropriate to different needs|Use identical difficulty for every task regardless of need|Only teach the fastest learner|Avoid checking progress|Differentiated support helps learners develop from their starting points.
3|A quiz shows most students misunderstood one concept. What should the teacher do next?|Review the misconception, reteach, and check understanding again|Ignore the result and move on|Increase marks without feedback|Repeat every lesson independently of results|Assessment evidence can guide responsive teaching.
3|A student gives a correct answer but cannot explain how. What is useful follow-up?|Ask them to show their reasoning through an example|Assume full mastery immediately|Give only the correct answer again|Avoid asking any further question|Application and explanation reveal understanding beyond recall.
""",
"Organization": """
1|Several tasks have deadlines. What is a useful first step?|List the tasks and their deadlines|Start only the most enjoyable task|Keep all deadlines in memory|Ignore deadlines until the last day|Making tasks and deadlines visible supports planning.
1|What helps track progress on a project?|A checklist or task board|Randomly renaming files|Keeping all tasks unrecorded|Removing responsibility assignments|A visible task list helps track completion.
2|Two tasks depend on receiving work from another person. What should you do?|Identify the dependency and agree on handoff timing|Schedule both tasks as if no dependency exists|Wait without communicating|Remove the dependent tasks from the project|Planning dependencies makes schedules more realistic.
2|An urgent task arrives during a planned work session. What is a sensible response?|Reassess priorities and adjust the schedule|Abandon every existing task permanently|Do all tasks at once|Ignore the new information|Reprioritization responds to changing constraints.
3|A group repeatedly misses deadlines because responsibilities are unclear. What would help most?|Assign owners, deliverables and check-in dates|Increase the number of meetings without assigning work|Keep duties ambiguous|Require everyone to complete every task separately|Clear ownership and review points improve coordination.
3|A project estimate is uncertain. Which plan is more robust?|Include a buffer and review progress against milestones|Assume no delay can happen|Set a deadline without breaking down tasks|Change all deadlines every day|A buffer and milestones help manage uncertainty.
""",
"Empathy": """
1|Someone seems upset after receiving feedback. What is a considerate response?|Ask if they want to talk and listen without assuming|Tell them they must feel fine|Make a joke about their reaction|Publicly explain their feelings for them|Listening and respecting their choice avoids assumptions.
1|A friend describes a difficult experience. What supports understanding?|Listen and ask respectful clarifying questions|Interrupt to compare every detail to yourself|Dismiss their concern immediately|Supply advice before hearing them|Listening first helps understand another person's perspective.
2|A teammate is quieter than usual. What is a respectful approach?|Check in privately and respect their choice not to share|Demand an explanation in front of everyone|Assume they are angry at the team|Tell others you know what they feel|Private, non-pressuring communication respects boundaries.
2|A colleague disagrees with your idea. How can you show consideration?|Ask about their reasoning and acknowledge their concern|Treat disagreement as a personal attack|Dismiss their concern without hearing it|Insist they agree before speaking|Perspective-taking allows disagreement while maintaining respect.
3|Two participants have different needs during a meeting. What is the most inclusive response?|Ask about both needs and explore feasible adjustments|Assume one person's needs are universally correct|Exclude both participants|Avoid asking what would help|Inclusive decisions consider different needs and constraints.
3|Someone asks for help you cannot provide. What is a considerate, honest response?|Acknowledge their request and explain your limits while suggesting suitable support|Promise support you cannot deliver|Ignore the request without explanation|Speak on their behalf without permission|Consideration can include clear boundaries and appropriate support.
""",
"Finance": """
1|A business has revenue of 50,000 and expenses of 35,000. What is its profit before tax?|15,000|85,000|35,000|50,000|Profit here equals revenue minus expenses.
1|What is a budget?|A plan for expected income and spending|A list of every product in a store|An unlimited source of money|A measure of website visits|A budget plans how resources are allocated.
2|A product costs 80 and sells for 100. What is gross profit per unit before other costs?|20|80|100|180|Selling price minus cost equals 20.
2|A company has assets of 120,000 and liabilities of 70,000. What is equity under the basic accounting equation?|50,000|190,000|70,000|120,000|Equity equals assets minus liabilities.
3|A company shows accounting profit but has delayed customer payments. What financial issue could still arise?|A cash flow shortage|Guaranteed excess cash|Automatic elimination of liabilities|An increase in cash that is certain|Profit and available cash are different measures.
3|Sales rise from 100 to 120 units while unit price stays unchanged. What is revenue growth?|20%|12%|120%|0%|Revenue rises in proportion to units when price stays constant.
""",
"Research": """
1|Which source is preferable for supporting a factual academic claim?|A relevant primary study with documented methods|An anonymous rumor|An unverified slogan|An unrelated advertisement|Documented relevant evidence is more useful than unsupported claims.
1|Why cite a source?|Credit the author and allow verification|Make an unsupported claim automatically true|Replace the need for accuracy|Hide where information came from|Citations support traceability and attribution.
2|Two credible studies reach differing conclusions. What is useful next?|Compare methods, samples and limitations|Select whichever agrees with you|Ignore both without reading|Average the titles|Differences in design and scope may explain differing findings.
2|What makes a research question more useful?|Specific scope and a question that can be investigated|A predetermined conclusion|An unrelated broad slogan|A question without any definable subject|A clear research question guides evidence collection.
3|A survey uses only volunteers from one class to represent a whole university. What limitation matters?|The sample may not represent the wider population|The number of fonts used|All survey questions are necessarily wrong|The data cannot have any value|Sampling bias and limited representativeness constrain generalization.
3|What would strengthen a claim about the effectiveness of a new method?|Relevant comparative evidence with transparent limitations|A claim repeated without evidence|An attractive title only|An untraceable anecdote chosen after results|Transparent comparative evidence helps evaluate the claim.
""",
"Visual arts": """
1|Which design principle helps readers identify the most important element?|Visual hierarchy|Random alignment|Identical emphasis on every element|Adding unrelated decoration|Hierarchy directs attention to key information.
1|What does contrast commonly help create in a composition?|Clear distinction between elements|Identical appearance of every element|Automatic alignment of all text|A complete absence of focal points|Contrast makes important differences visible.
2|A white headline is hard to read on a pale background. What should you improve?|Contrast between text and background|The number of decorative shapes|The file name|The length of the headline only|Adequate contrast improves legibility.
2|Which approach helps a layout appear consistent?|Repeat a coherent palette, alignment and spacing|Choose a different font for each word|Use unrelated styles throughout|Remove all margins|Consistent design elements create visual unity.
3|A poster contains five equally dominant headings. How can the reading order be improved?|Set a clear main heading and subordinate other information|Increase every heading to the same larger size|Remove all spacing|Make every heading a different unrelated colour|Hierarchy and spacing establish a purposeful reading order.
3|When adapting a logo for a tiny sidebar, what is a key consideration?|Maintain a recognizable silhouette and clear spacing|Add more small details|Use long subheadings inside the icon|Make contrast as low as possible|Simple shapes and spacing make small logos legible.
""",
"Practical problem solving": """
1|When an unexpected problem occurs, what is the best initial step?|Clarify the problem and constraints|Choose a solution before understanding the issue|Change every variable at once|Ignore the observable symptoms|Clearly defining the problem guides the next steps.
1|A solution fails during testing. What should you do?|Review the evidence and adjust the approach|Hide the failure|Assume testing was unnecessary|Repeat without changing or investigating anything|Learning from test results helps improve solutions.
2|A printer has stopped responding to a print request. What is a reasonable basic check?|Check its connection, queue and displayed status|Replace every part immediately|Delete unrelated documents|Change the room lighting|Simple observable checks can help isolate the issue.
2|You have limited time for a project. How should you choose a solution?|Compare options against requirements and available resources|Choose the most complicated option automatically|Ignore the deadline|Use a random choice without criteria|Decision criteria balance feasibility and effectiveness.
3|A process works sometimes but fails when demand rises. How should you investigate?|Observe failures under different demand levels and isolate likely bottlenecks|Assume all failures have the same cause without testing|Change unrelated settings at random|Ignore successful cases completely|Systematic observations under varied conditions can reveal bottlenecks.
3|A proposed fix improves speed but creates more errors. What is the best next action?|Evaluate both outcomes and revise the solution|Measure speed only|Hide the errors|Assume that faster always means better|Effective solutions should balance important performance and quality criteria.
""",
}

SCENARIO_SKILLS = frozenset({"Communication", "Creativity", "Writing", "Teaching", "Organization", "Empathy", "Visual arts", "Practical problem solving"})

def _make_bank():
    bank = {}
    assert set(RAW) == set(SKILLS), "Question bank must cover every existing skill."
    for skill in SKILLS:
        rows = []
        for n, line in enumerate(RAW[skill].strip().splitlines(), 1):
            level, prompt, answer, a, b, c, explanation = line.split("|")
            rows.append(Question(f"{SKILLS.index(skill)}-{n}", skill, int(level), prompt,
                                 answer, (a,b,c), explanation))
        assert len(rows)==6 and sorted(q.level for q in rows)==[1,1,2,2,3,3]
        assert all(len(set((q.answer,*q.distractors)))==4 for q in rows)
        bank[skill] = tuple(rows)
    return bank

BANK = _make_bank()
BY_ID = {q.id:q for rows in BANK.values() for q in rows}
