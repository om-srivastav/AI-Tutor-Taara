/* Placeholder quiz bank — swap for GET /api/quiz?class=&subject= later */
const QUIZ_BANK = {
  Mathematics: [
    { q: "What is 7 + 8?", options: ["14","15","16","13"], answer: 1, emoji: "➕" },
    { q: "How many sides does a triangle have?", options: ["2","3","4","5"], answer: 1, emoji: "🔺" },
    { q: "What is 5 × 4?", options: ["18","20","24","16"], answer: 1, emoji: "✖️" },
    { q: "Which number comes after 99?", options: ["100","98","101","90"], answer: 0, emoji: "🔢" },
    { q: "Half of 10 is?", options: ["4","5","6","2"], answer: 1, emoji: "➗" }
  ],
  Science: [
    { q: "Which part of the plant makes food?", options: ["Root","Stem","Leaf","Flower"], answer: 2, emoji: "🌿" },
    { q: "What do we breathe in to live?", options: ["Carbon dioxide","Oxygen","Smoke","Helium"], answer: 1, emoji: "🌬️" },
    { q: "Which animal lays eggs?", options: ["Dog","Cow","Hen","Cat"], answer: 2, emoji: "🐔" },
    { q: "The sun rises in the?", options: ["West","North","East","South"], answer: 2, emoji: "🌅" },
    { q: "Ice is the ___ form of water.", options: ["Gas","Solid","Liquid","Plasma"], answer: 1, emoji: "🧊" }
  ],
  English: [
    { q: "Choose the plural of 'child'.", options: ["Childs","Children","Childes","Childrens"], answer: 1, emoji: "📖" },
    { q: "Which word is a verb?", options: ["Happy","Run","Table","Blue"], answer: 1, emoji: "🏃" },
    { q: "Opposite of 'big' is?", options: ["Large","Huge","Small","Tall"], answer: 2, emoji: "🔍" },
    { q: "Pick the correctly spelled word.", options: ["Recieve","Receive","Receeve","Receve"], answer: 1, emoji: "✏️" },
    { q: "A group of stars forms a ___.", options: ["Cloud","Constellation","Comet","Nation"], answer: 1, emoji: "⭐" }
  ],
  Hindi: [
    { q: "'पानी' का अंग्रेज़ी में अर्थ है?", options: ["Fire","Water","Air","Earth"], answer: 1, emoji: "💧" },
    { q: "'सूरज' शब्द का विलोम (उल्टा) क्या है 'चाँद' के लिए इशारा — सूरज दिन में, चाँद ___ में दिखता है।", options: ["सुबह","रात","शाम","दोपहर"], answer: 1, emoji: "🌙" },
    { q: "'बड़ा' का विलोम शब्द क्या है?", options: ["ऊँचा","छोटा","मोटा","लंबा"], answer: 1, emoji: "🔎" },
    { q: "'गाय' किस प्रकार का शब्द है?", options: ["संज्ञा", "क्रिया", "विशेषण", "सर्वनाम"], answer: 0, emoji: "🐄" },
    { q: "'क' से कौन सा शब्द शुरू होता है?", options: ["घर","कमल","सूरज","मछली"], answer: 1, emoji: "🌸" }
  ]
};

function getQuizSet(subject){
  return QUIZ_BANK[subject] || QUIZ_BANK.Mathematics;
}
