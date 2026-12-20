const modele = {
  "base": -1.1359334278954407,
  "seuils": [
    0.05,
    0.2
  ],
  "champs": {
    "Salaire_Mensuel_DH": [
      "Salaire mensuel (DH)",
      0,
      49999,
      [
        4000,
        10000,
        25001
      ],
      [
        "< 4 000",
        "4 000 à 9 999",
        "10 000 à 25 000",
        "> 25 000"
      ],
      [
        0.0,
        1.391526712760872,
        0.42791850001419196,
        -1.813573629464852
      ]
    ],
    "Ratio_Endettement_Brut": [
      "Endettement (%)",
      10,
      65,
      [
        30,
        45
      ],
      [
        "< 30 %",
        "30 à moins de 45 %",
        "45 % et plus"
      ],
      [
        -0.5875193756588021,
        0.0923817527817536,
        0.5010092061872599
      ]
    ],
    "Score_Creditinfo_Externe": [
      "Note Creditinfo",
      300,
      849,
      [
        500,
        700
      ],
      [
        "300 à 499",
        "500 à 699",
        "700 à 849"
      ],
      [
        1.0745867545489856,
        0.07935021937979404,
        -1.14806539061856
      ]
    ],
    "Nb_Retards_30j_Bureau": [
      "Retards de 30 jours",
      0,
      3,
      [
        1,
        2
      ],
      [
        "Aucun",
        "Un",
        "Deux ou plus"
      ],
      [
        -0.9549631402674096,
        0.1762255926074855,
        0.7846091309701365
      ]
    ],
    "Nb_Rejets_Prelevement_3M": [
      "Rejets sur 3 mois",
      0,
      4,
      [
        1,
        2
      ],
      [
        "Aucun",
        "Un",
        "Deux ou plus"
      ],
      [
        -0.6584329900568759,
        -0.042857378165447185,
        0.7071619515325367
      ]
    ],
    "Solde_Moyen_3M_DH": [
      "Solde moyen sur 3 mois (DH)",
      -10000,
      49999,
      [
        0,
        20000
      ],
      [
        "Négatif",
        "0 à 19 999",
        "20 000 et plus"
      ],
      [
        0.7776578515782963,
        0.014067952234125838,
        -0.7858542205022111
      ]
    ],
    "Anciennete_Prof_Mois": [
      "Ancienneté (mois)",
      3,
      299,
      [
        36,
        120
      ],
      [
        "3 à 35",
        "36 à 119",
        "120 et plus"
      ],
      [
        0.3950729664522568,
        0.13470914882795565,
        -0.5239105319700063
      ]
    ]
  },
  "politique": {
    "A": 600,
    "B": 28.85390081777927,
    "EAD": 60000,
    "LGD": 0.4,
    "revue": 1200,
    "marge": 1500
  },
  "diagnostic": [
    {
      "Variable": "Âge (ans)",
      "IV": 0.008241812971526,
      "Chi2": 0.731108278463205,
      "ddl": 2,
      "p": 0.693812075843178,
      "p_Bonferroni": 1.0,
      "Minimum_attendu": 13.146666666666667,
      "Retenue": false
    },
    {
      "Variable": "Salaire mensuel (DH)",
      "IV": 1.15609750233911,
      "Chi2": 119.97641467949794,
      "ddl": 2,
      "p": 8.86038458970002e-27,
      "p_Bonferroni": 7.08830767176002e-26,
      "Minimum_attendu": 13.367619047619048,
      "Retenue": true
    },
    {
      "Variable": "Endettement (%)",
      "IV": 0.204920621098436,
      "Chi2": 19.240195830091537,
      "ddl": 2,
      "p": 6.6381117625e-05,
      "p_Bonferroni": 0.000531048940997,
      "Minimum_attendu": 32.48,
      "Retenue": true
    },
    {
      "Variable": "Note Creditinfo",
      "IV": 0.478512778322353,
      "Chi2": 42.96197869795459,
      "ddl": 2,
      "p": 4.68732e-10,
      "p_Bonferroni": 3.749858e-09,
      "Minimum_attendu": 30.16,
      "Retenue": true
    },
    {
      "Variable": "Retards de 30 jours",
      "IV": 0.172956798326223,
      "Chi2": 21.720260366903602,
      "ddl": 2,
      "p": 1.9209027955e-05,
      "p_Bonferroni": 0.00015367222364,
      "Minimum_attendu": 9.16952380952381,
      "Retenue": true
    },
    {
      "Variable": "Rejets sur 3 mois",
      "IV": 0.115506283228395,
      "Chi2": 13.402830437811378,
      "ddl": 2,
      "p": 0.001229171124959,
      "p_Bonferroni": 0.009833368999671,
      "Minimum_attendu": 12.373333333333333,
      "Retenue": true
    },
    {
      "Variable": "Solde moyen sur 3 mois (DH)",
      "IV": 0.211232631214579,
      "Chi2": 24.048024484367897,
      "ddl": 2,
      "p": 5.998433284e-06,
      "p_Bonferroni": 4.7987466271e-05,
      "Minimum_attendu": 18.11809523809524,
      "Retenue": true
    },
    {
      "Variable": "Ancienneté (mois)",
      "IV": 0.096979139478989,
      "Chi2": 10.237829631498483,
      "ddl": 2,
      "p": 0.005982511500964,
      "p_Bonferroni": 0.047860092007708,
      "Minimum_attendu": 13.92,
      "Retenue": true
    }
  ],
  "rhoMax": 0.08246529110027513
};