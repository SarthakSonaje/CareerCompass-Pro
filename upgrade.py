from careers import SKILLS, PROFILES, FIELDS
from career_details import DETAILS

EXAMPLES = ['write a function','solve an equation','solve a reasoning puzzle','explain an idea clearly','generate alternative ideas','interpret a dataset','build a web page','explain a network diagram','query a database','explain cloud storage','evaluate a hypothesis','explain cell functions','sketch a mechanism','interpret a floor plan','write a structured article','explain a lesson','organize a schedule','understand another perspective','interpret a budget','compare reliable sources','create a visual composition','solve a practical problem']
RESOURCES = {'Technology':('freeCodeCamp','https://www.freecodecamp.org/learn/'),'Engineering':('MIT OpenCourseWare','https://ocw.mit.edu/'),'Science':('OpenStax','https://openstax.org/subjects/science'),'Health':('OpenStax','https://openstax.org/subjects/science'),'Business':('Khan Academy','https://www.khanacademy.org/'),'Creative':('OpenLearn','https://www.open.edu/openlearn/'),'Education':('OpenLearn','https://www.open.edu/openlearn/'),'Media':('OpenLearn','https://www.open.edu/openlearn/'),'Public service':('OpenLearn','https://www.open.edu/openlearn/')}
QUESTIONS = [('Python','Which structure stores key-value pairs?',['List','Dictionary','Tuple'],1),('Mathematics','What is the mean of 2, 4 and 6?',['3','4','6'],1),('Research','Which is best evidence for a claim?',['An anonymous rumor','A relevant documented study','A guess'],1),('Communication','What helps clarify a misunderstanding?',['Ask a clarifying question','Ignore it','Repeat louder'],0),('SQL','Which command retrieves rows?',['DELETE','SELECT','DROP'],1),('Scientific reasoning','What should a fair comparison control?',['Relevant variables','The conclusion','The desired result'],0)]
def blended(votes, interests):
    scores=dict(votes)
    return sorted(((c, .8*scores.get(c,0)+.2*float(FIELDS[c] in interests) if interests else scores.get(c,0)) for c in PROFILES),key=lambda t:(-t[1],t[0]))
def compare_models(train,test):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support
    X,y=zip(*train); T,z=zip(*test)
    models={'KNN (standard distance weights)':KNeighborsClassifier(n_neighbors=25,weights='distance'),'Random forest':RandomForestClassifier(n_estimators=100,random_state=42),'Decision tree':DecisionTreeClassifier(random_state=42),'Logistic regression':LogisticRegression(max_iter=2000)}
    rows=[]
    for name,model in models.items():
        model.fit(X,y); pred=model.predict(T); p,r,f,_=precision_recall_fscore_support(z,pred,average='macro',zero_division=0); rows.append(dict(Model=name,Accuracy=round(accuracy_score(z,pred),3),Precision=round(p,3),Recall=round(r,3),F1=round(f,3)))
    return rows
