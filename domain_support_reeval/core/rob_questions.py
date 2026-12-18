"""RoB 2 signalling questions used in the study workflow.

Source: Cochrane Risk of Bias 2 tool.
https://www.riskofbias.info/welcome/rob-2-0-tool
"""

# Domain 2 uses different SQ sets by effect type (assignment/adherence).
ROB_SIGNAL_QUESTIONS = {
    "D1": [
        "1.1 Was the allocation sequence adequately generated?",
        "1.2 Was the allocation sequence concealed until participants were enrolled and assigned to interventions?",
        "1.3 Did baseline differences between intervention groups suggest a problem with the randomization process?",
    ],
    "D2_assignment": [
        "2.1 Were participants aware of their assigned intervention during the trial?",
        "2.2 Were carers and people delivering the interventions aware of participants' assigned intervention during the trial?",
        "2.3 Were there deviations from the intended intervention that arose because of the trial context?",
        "2.4 Were these deviations likely to have affected the outcome?",
        "2.5 Were these deviations from intended intervention balanced between groups?",
        "2.6 Was an appropriate analysis used to estimate the effect of assignment to intervention?",
        "2.7 Was there potential for a substantial impact (on the result) of the failure to analyse participants in the group to which they were randomized?",
    ],
    "D2_adherence": [
        "2.1 Were participants aware of their assigned intervention during the trial?",
        "2.2 Were carers and people delivering the interventions aware of participants' assigned intervention during the trial?",
        "2.3 Were important non-protocol interventions balanced across intervention groups?",
        "2.4 Were there failures in implementing the intervention that could have affected the outcome?",
        "2.5 Was there non-adherence to the assigned intervention regimen that could have affected participants' outcomes?",
        "2.6 Was an appropriate analysis used to estimate the effect of adhering to the intervention?",
    ],
    "D3": [
        "3.1 Were data for this outcome available for all, or nearly all, participants randomized?",
        "3.2 Is there evidence that the result was not biased by missing outcome data?",
        "3.3 Could missingness in the outcome depend on its true value?",
        "3.4 Is it likely that missingness in the outcome depended on its true value?",
    ],
    "D4": [
        "4.1 Was the method of measuring the outcome inappropriate?",
        "4.2 Could measurement or ascertainment of the outcome have differed between intervention groups?",
        "4.3 Were outcome assessors aware of the intervention received by study participants?",
        "4.4 Could assessment of the outcome have been influenced by knowledge of intervention received?",
        "4.5 Is it likely that assessment of the outcome was influenced by knowledge of intervention received?",
    ],
    "D5": [
        "5.1 Were the data that produced this result analysed in accordance with a pre-specified analysis plan that was finalized before unblinded outcome data were available for analysis?",
        "5.2 Is the numerical result being assessed likely to have been selected, on the basis of the results, from multiple eligible outcome measurements within the outcome domain?",
        "5.3 Is the numerical result being assessed likely to have been selected, on the basis of the results, from multiple eligible analyses of the data?",
    ],
}
