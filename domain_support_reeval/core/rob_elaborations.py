"""RoB 2 elaborations sourced from elaboration.csv."""

ROB_SQ_ELABORATIONS = {'D1': {'1.1': "Answer 'Yes' if a random component was used in the sequence generation process. "
               'Examples include computer-generated random numbers; reference to a random number '
               'table; coin tossing; shuffling cards or envelopes; throwing dice; or drawing lots. '
               'Minimization is generally implemented with a random element (at least when the '
               'scores are equal), so an allocation sequence that is generated using minimization '
               "should generally be considered to be random. Answer 'No' if no random element was "
               'used in generating the allocation sequence or the sequence is predictable. '
               'Examples include alternation; methods based on dates (of birth or admission); '
               'patient record numbers; allocation decisions made by clinicians or participants; '
               'allocation based on the availability of the intervention; or any other systematic '
               "or haphazard method. Answer 'No information' if the only information about "
               'randomization methods is a statement that the study is randomized. In some '
               "situations a judgement may be made to answer 'Probably no' or 'Probably yes'.",
        '1.2': "Answer 'Yes' if the trial used any form of remote or centrally administered method "
               'to allocate interventions to participants, where the process of allocation is '
               'controlled by an external unit or organization, independent of the enrolment '
               'personnel (e.g. independent central pharmacy, telephone or internet-based '
               "randomization service providers). Answer 'Yes' if envelopes or drug containers "
               'were used appropriately. Envelopes should be opaque, sequentially numbered, sealed '
               'with a tamper-proof seal and opened only after the envelope has been irreversibly '
               'assigned to the participant. Drug containers should be sequentially numbered and '
               'of identical appearance, and dispensed or administered only after they have been '
               'irreversibly assigned to the participant. This level of detail is rarely provided '
               "in reports, and a judgement may be required to justify an answer of 'Probably yes' "
               "or 'Probably no'. Answer 'No' if there is reason to suspect that the enrolling "
               'investigator or the participant had knowledge of the forthcoming allocation.',
        '1.3': 'Note that differences that are compatible with chance do not lead to a risk of '
               "bias. A small number of differences identified as 'statistically significant' at "
               'the conventional 0.05 threshold should usually be considered to be compatible with '
               "chance. Answer 'No' if no imbalances are apparent or if any observed imbalances "
               "are compatible with chance. Answer 'Yes' if there are imbalances that indicate "
               'problems with the randomization process, including: (1) substantial differences '
               'between intervention group sizes, compared with the intended allocation ratio; or '
               '(2) a substantial excess in statistically significant differences in baseline '
               'characteristics between intervention groups, beyond that expected by chance; or '
               '(3) imbalance in one or more key prognostic factors, or baseline measures of '
               'outcome variables, that is very unlikely to be due to chance and for which the '
               'between-group difference is big enough to result in bias in the intervention '
               "effect estimate. Also answer 'Yes' if there are other reasons to suspect that the "
               'randomization process was problematic: (4) excessive similarity in baseline '
               "characteristics that is not compatible with chance. Answer 'No information' when "
               'there is no useful baseline information available (e.g. abstracts, or studies that '
               'reported only baseline characteristics of participants in the final analysis). The '
               'answer to this question should not influence answers to questions 1.1 or 1.2. For '
               'example, if the trial has large baseline imbalances, but authors report adequate '
               'randomization methods, questions 1.1 and 1.2 should still be answered on the basis '
               'of the reported adequate methods, and any concerns about the imbalance should be '
               'raised in the answer to the question 1.3 and reflected in the domain-level '
               'risk-of-bias judgement.'},
 'D2_assignment': {'2.1': 'If participants are aware of their assigned intervention it is more '
                          'likely that health-related behaviours will differ between the '
                          'intervention groups. Blinding participants, most commonly through use '
                          'of a placebo or sham intervention, may prevent such differences. If '
                          'participants experienced side effects or toxicities that they knew to '
                          "be specific to one of the interventions, answer this question 'Yes' or "
                          "'Probably yes'.",
                   '2.2': 'If carers or people delivering the interventions are aware of the '
                          'assigned intervention then its implementation, or administration of '
                          'non-protocol interventions, may differ between the intervention groups. '
                          'Blinding may prevent such differences. If participants experienced side '
                          'effects or toxicities that carers or people delivering the '
                          'interventions knew to be specific to one of the interventions, answer '
                          "'Yes' or 'Probably yes'. If randomized allocation was not concealed, "
                          'then it is likely that carers and people delivering the interventions '
                          "were aware of participants' assigned intervention during the trial.",
                   '2.3': 'For the effect of assignment to intervention, this domain assesses '
                          'problems that arise when changes from assigned intervention that are '
                          'inconsistent with the trial protocol arose because of the trial '
                          'context. We use the term trial context to refer to effects of '
                          'recruitment and engagement activities on trial participants and when '
                          'trial personnel (carers or people delivering the interventions) '
                          'undermine the implementation of the trial protocol in ways that would '
                          'not happen outside the trial. For example, the process of securing '
                          'informed consent may lead participants subsequently assigned to the '
                          'comparator group to feel unlucky and therefore seek the experimental '
                          'intervention, or other interventions that improve their prognosis. '
                          "Answer 'Yes' or 'Probably yes' only if there is evidence, or strong "
                          'reason to believe, that the trial context led to failure to implement '
                          'the protocol interventions or to implementation of interventions not '
                          "allowed by the protocol. Answer 'No' or 'Probably no' if there were "
                          'changes from assigned intervention that are inconsistent with the trial '
                          'protocol, such as non-adherence to intervention, but these are '
                          "consistent with what could occur outside the trial context. Answer 'No' "
                          "or 'Probably no' for changes to intervention that are consistent with "
                          'the trial protocol, for example cessation of a drug intervention '
                          'because of acute toxicity or use of additional interventions whose aim '
                          'is to treat consequences of one of the intended interventions. If '
                          'blinding is compromised because participants report side effects or '
                          "toxicities that are specific to one of the interventions, answer 'Yes' "
                          "or 'Probably yes' only if there were changes from assigned intervention "
                          'that are inconsistent with the trial protocol and arose because of the '
                          "trial context. The answer 'No information' may be appropriate, because "
                          'trialists do not always report whether deviations arose because of the '
                          'trial context.',
                   '2.4': 'Changes from assigned intervention that are inconsistent with the trial '
                          'protocol and arose because of the trial context will impact on the '
                          'intervention effect estimate if they affect the outcome, but not '
                          'otherwise.',
                   '2.5': 'Changes from assigned intervention that are inconsistent with the trial '
                          'protocol and arose because of the trial context are more likely to '
                          'impact on the intervention effect estimate if they are not balanced '
                          'between the intervention groups.',
                   '2.6': 'Both intention-to-treat (ITT) analyses and modified intention-to-treat '
                          '(mITT) analyses excluding participants with missing outcome data should '
                          "be considered appropriate. Both naïve 'per-protocol' analyses "
                          '(excluding trial participants who did not receive their assigned '
                          "intervention) and 'as treated' analyses (in which trial participants "
                          'are grouped according to the intervention that they received, rather '
                          'than according to their assigned intervention) should be considered '
                          'inappropriate. Analyses excluding eligible trial participants '
                          'post-randomization should also be considered inappropriate, but '
                          'post-randomization exclusions of ineligible participants (when '
                          'eligibility was not confirmed until after randomization, and could not '
                          'have been influenced by intervention group assignment) can be '
                          'considered appropriate.',
                   '2.7': 'This question addresses whether the number of participants who were '
                          'analysed in the wrong intervention group, or excluded from the '
                          'analysis, was sufficient that there could have been a substantial '
                          'impact on the result. It is not possible to specify a precise rule: '
                          'there may be potential for substantial impact even if fewer than 5% of '
                          'participants were analysed in the wrong group or excluded, if the '
                          'outcome is rare or if exclusions are strongly related to prognostic '
                          'factors.'},
 'D2_adherence': {'2.1': 'If participants are aware of their assigned intervention it is more '
                         'likely that health-related behaviours will differ between the '
                         'intervention groups. Blinding participants, most commonly through use of '
                         'a placebo or sham intervention, may prevent such differences. If '
                         'participants experienced side effects or toxicities that they knew to be '
                         "specific to one of the interventions, answer this question 'Yes' or "
                         "'Probably yes'.",
                  '2.2': 'If carers or people delivering the interventions are aware of the '
                         'assigned intervention then its implementation, or administration of '
                         'non-protocol interventions, may differ between the intervention groups. '
                         'Blinding may prevent such differences. If participants experienced side '
                         'effects or toxicities that carers or people delivering the interventions '
                         "knew to be specific to one of the interventions, answer 'Yes' or "
                         "'Probably yes'. If randomized allocation was not concealed, then it is "
                         'likely that carers and people delivering the interventions were aware of '
                         "participants' assigned intervention during the trial.",
                  '2.3': 'This question is asked only if the preliminary considerations specify '
                         'that the assessment will address imbalance of important non-protocol '
                         'interventions between intervention groups. Important non-protocol '
                         'interventions are the additional interventions or exposures that: (1) '
                         'are inconsistent with the trial protocol; (2) trial participants might '
                         'receive with or after starting their assigned intervention; and (3) are '
                         'prognostic for the outcome. Risk of bias will be higher if there is '
                         'imbalance in such interventions between the intervention groups.',
                  '2.4': 'This question is asked only if the preliminary considerations specify '
                         'that the assessment will address failures in implementing the '
                         'intervention that could have affected the outcome. Risk of bias will be '
                         'higher if the intervention was not implemented as intended by, for '
                         "example, the health care professionals delivering care. Answer 'No' or "
                         "'Probably no' if implementation of the intervention was successful for "
                         'most participants.',
                  '2.5': 'This question is asked only if the preliminary considerations specify '
                         'that the assessment will address non-adherence that could have affected '
                         "participants' outcomes. Non-adherence includes imperfect compliance with "
                         'a sustained intervention, cessation of intervention, crossovers to the '
                         'comparator intervention and switches to another active intervention. '
                         'Consider available information on the proportion of study participants '
                         'who continued with their assigned intervention throughout follow up, and '
                         "answer 'Yes' or 'Probably yes' if the proportion who did not adhere is "
                         "high enough to raise concerns. Answer 'No' for studies of interventions "
                         'that are administered once, so that imperfect adherence is not possible, '
                         'and all or most participants received the assigned intervention.',
                  '2.6': "Both naive 'per-protocol' analyses (excluding trial participants who did "
                         "not receive their allocated intervention) and 'as treated' analyses "
                         '(comparing trial participants according to the intervention they '
                         'actually received) will usually be inappropriate for estimating the '
                         "effect of adhering to intervention (the 'per-protocol' effect). However, "
                         'it is possible to use data from a randomized trial to derive an unbiased '
                         'estimate of the effect of adhering to intervention. Examples of '
                         'appropriate methods include: (1) instrumental variable analyses to '
                         'estimate the effect of receiving the assigned intervention in trials in '
                         'which a single intervention, administered only at baseline and with '
                         'all-or-nothing adherence, is compared with standard care; and (2) '
                         'inverse probability weighting to adjust for censoring of participants '
                         'who cease adherence to their assigned intervention, in trials of '
                         'sustained treatment strategies. These methods depend on strong '
                         'assumptions, which should be appropriate and justified if the answer to '
                         "this question is 'Yes' or 'Probably yes'. It is possible that a paper "
                         'reports an analysis based on such methods without reporting information '
                         'on the deviations from intended intervention, but it would be hard to '
                         'judge such an analysis to be appropriate in the absence of such '
                         'information. If an important non-protocol intervention was administered '
                         'to all participants in one intervention group, adjustments cannot be '
                         'made to overcome this. Some examples of analysis strategies that would '
                         'not be appropriate to estimate the effect of adhering to intervention '
                         "are (i) 'Intention to treat (ITT) analysis', (ii) 'per protocol "
                         "analysis', (iii) 'as-treated analysis', (iv) 'analysis by treatment "
                         "received'."},
 'D3': {'3.1': 'The appropriate study population for an analysis of the intention to treat effect '
               'is all randomized participants. "Nearly all" should be interpreted as that the '
               'number of participants with missing outcome data is sufficiently small that their '
               'outcomes, whatever they were, could have made no important difference to the '
               'estimated effect of intervention. For continuous outcomes, availability of data '
               'from 95% of the participants will often be sufficient. For dichotomous outcomes, '
               'the proportion required is directly linked to the risk of the event. If the '
               'observed number of events is much greater than the number of participants with '
               "missing outcome data, the bias would necessarily be small. Only answer 'No "
               "information' if the trial report provides no information about the extent of "
               'missing outcome data. This situation will usually lead to a judgement that there '
               'is a high risk of bias due to missing outcome data. Note that imputed data should '
               "be regarded as missing data, and not considered as 'outcome data' in the context "
               'of this question.',
        '3.2': 'Evidence that the result was not biased by missing outcome data may come from: (1) '
               'analysis methods that correct for bias; or (2) sensitivity analyses showing that '
               'results are little changed under a range of plausible assumptions about the '
               'relationship between missingness in the outcome and its true value. However, '
               'imputing the outcome variable, either through methods such as '
               "'last-observation-carried-forward' or via multiple imputation based only on "
               'intervention group, should not be assumed to correct for bias due to missing '
               'outcome data.',
        '3.3': 'If loss to follow up, or withdrawal from the study, could be related to '
               "participants' health status, then it is possible that missingness in the outcome "
               'was influenced by its true value. However, if all missing outcome data occurred '
               'for documented reasons that are unrelated to the outcome then the risk of bias due '
               'to missing outcome data will be low (for example, failure of a measuring device or '
               'interruptions to routine data collection). In time-to-event analyses, participants '
               'censored during trial follow-up, for example because they withdrew from the study, '
               'should be regarded as having missing outcome data, even though some of their '
               'follow up is included in the analysis.',
        '3.4': 'This question distinguishes between situations in which (i) missingness in the '
               "outcome could depend on its true value (assessed as 'Some concerns') from those in "
               'which (ii) it is likely that missingness in the outcome depended on its true value '
               "(assessed as 'High risk of bias'). Five reasons for answering 'Yes' are: 1. "
               'Differences between intervention groups in the proportions of missing outcome '
               'data. If there is a difference between the effects of the experimental and '
               'comparator interventions on the outcome, and the missingness in the outcome is '
               'influenced by its true value, then the proportions of missing outcome data are '
               'likely to differ between intervention groups. Such a difference suggests a risk of '
               'bias due to missing outcome data, because the trial result will be sensitive to '
               'missingness in the outcome being related to its true value. For '
               'time-to-event-data, the analogue is that rates of censoring (loss to follow-up) '
               'differ between the intervention groups. 2. Reported reasons for missing outcome '
               'data provide evidence that missingness in the outcome depends on its true value; '
               '3. Reported reasons for missing outcome data differ between the intervention '
               'groups; 4. The circumstances of the trial make it likely that missingness in the '
               'outcome depends on its true value. For example, in trials of interventions to '
               'treat schizophrenia it is widely understood that continuing symptoms make drop out '
               "more likely. 5. In time-to-event analyses, participants' follow up is censored "
               'when they stop or change their assigned intervention, for example because of drug '
               'toxicity or, in cancer trials, when participants switch to second-line '
               "chemotherapy. Answer 'No' if the analysis accounted for participant "
               'characteristics that are likely to explain the relationship between missingness in '
               'the outcome and its true value.'},
 'D4': {'4.1': 'This question aims to identify methods of outcome measurement (data collection) '
               'that are unsuitable for the outcome they are intended to evaluate. The question '
               'does not aim to assess whether the choice of outcome being evaluated was sensible '
               '(e.g. because it is a surrogate or proxy for the main outcome of interest). In '
               'most circumstances, for pre-specified outcomes, the answer to this question will '
               "be 'No' or 'Probably no'. Answer 'Yes' or 'Probably yes' if the method of "
               'measuring the outcome is inappropriate, for example because: (1) it is unlikely to '
               'be sensitive to plausible intervention effects (e.g. important ranges of outcome '
               'values fall outside levels that are detectable using the measurement method); or '
               '(2) the measurement instrument has been demonstrated to have poor validity.',
        '4.2': 'Comparable methods of outcome measurement (data collection) involve the same '
               'measurement methods and thresholds, used at comparable time points. Differences '
               "between intervention groups may arise because of 'diagnostic detection bias' in "
               'the context of passive collection of outcome data, or if an intervention involves '
               'additional visits to a healthcare provider, leading to additional opportunities '
               'for outcome events to be identified.',
        '4.3': "Answer 'No' if outcome assessors were blinded to intervention status. For "
               'participant-reported outcomes, the outcome assessor is the study participant.',
        '4.4': 'Knowledge of the assigned intervention could influence participant-reported '
               'outcomes (such as level of pain), observer-reported outcomes involving some '
               'judgement, and intervention provider decision outcomes. They are unlikely to '
               'influence observer-reported outcomes that do not involve judgement, for example '
               'all-cause mortality.',
        '4.5': 'This question distinguishes between situations in which (i) knowledge of '
               'intervention status could have influenced outcome assessment but there is no '
               "reason to believe that it did (assessed as 'Some concerns') from those in which "
               '(ii) knowledge of intervention status was likely to influence outcome assessment '
               "(assessed as 'High'). When there are strong levels of belief in either beneficial "
               'or harmful effects of the intervention, it is more likely that the outcome was '
               'influenced by knowledge of the intervention received. Examples may include '
               'patient-reported symptoms in trials of homeopathy, or assessments of recovery of '
               'function by a physiotherapist who delivered the intervention.'},
 'D5': {'5.1': "If the researchers' pre-specified intentions are available in sufficient detail, "
               'then planned outcome measurements and analyses can be compared with those '
               'presented in the published report(s). To avoid the possibility of selection of the '
               'reported result, finalization of the analysis intentions must precede availability '
               'of unblinded outcome data to the trial investigators. Changes to analysis plans '
               'that were made before unblinded outcome data were available, or that were clearly '
               'unrelated to the results (e.g. due to a broken machine making data collection '
               'impossible) do not raise concerns about bias in selection of the reported result.',
        '5.2': 'A particular outcome domain (i.e. a true state or endpoint of interest) may be '
               'measured in multiple ways. For example, the domain pain may be measured using '
               'multiple scales (e.g. a visual analogue scale and the McGill Pain Questionnaire), '
               'each at multiple time points (e.g. 3, 6 and 12 weeks post-treatment). If multiple '
               'measurements were made, but only one or a subset is reported on the basis of the '
               'results (e.g. statistical significance), there is a high risk of bias in the fully '
               'reported result. Attention should be restricted to outcome measurements that are '
               'eligible for consideration by the RoB 2 tool user. For example, if only a result '
               'using a specific measurement scale is eligible for inclusion in a meta-analysis '
               '(e.g. Hamilton Depression Rating Scale), and this is reported by the trial, then '
               'there would not be an issue of selection even if this result was reported (on the '
               'basis of the results) in preference to the result from a different measurement '
               "scale (e.g. Beck Depression Inventory). Answer 'Yes' or 'Probably yes' if: There "
               'is clear evidence (usually through examination of a trial protocol or statistical '
               'analysis plan) that a domain was measured in multiple eligible ways, but data for '
               'only one or a subset of measures is fully reported (without justification), and '
               'the fully reported result is likely to have been selected on the basis of the '
               'results. Selection on the basis of the results can arise from a desire for '
               'findings to be newsworthy, sufficiently noteworthy to merit publication, or to '
               'confirm a prior hypothesis. For example, trialists who have a preconception, or '
               'vested interest in showing, that an experimental intervention is beneficial may be '
               'inclined to report outcome measurements selectively that are favourable to the '
               "experimental intervention. Answer 'No' or 'Probably no' if: There is clear "
               'evidence (usually through examination of a trial protocol or statistical analysis '
               'plan) that all eligible reported results for the outcome domain correspond to all '
               'intended outcome measurements; or there is only one possible way in which the '
               'outcome domain can be measured (hence there is no opportunity to select from '
               'multiple measures); or outcome measurements are inconsistent across different '
               'reports on the same trial, but the trialists have provided the reason for the '
               "inconsistency and it is not related to the nature of the results. Answer 'No "
               "information' if: Analysis intentions are not available, or the analysis intentions "
               'are not reported in sufficient detail to enable an assessment, and there is more '
               'than one way in which the outcome domain could have been measured.',
        '5.3': 'A particular outcome measurement may be analysed in multiple ways, such as '
               'unadjusted and adjusted models; final value vs change from baseline vs analysis of '
               'covariance; transformations of variables; different definitions of composite '
               'outcomes; conversion of continuously scaled outcome to categorical data with '
               'different cut-points; different sets of covariates for adjustment; and different '
               'strategies for dealing with missing data. Applying multiple methods generates '
               'multiple effect estimates for a specific outcome. If multiple estimates are '
               'produced but only one or a subset is reported based on the results (e.g., '
               'statistical significance), there is a high risk of bias in the fully reported '
               'result. Focus should be on analyses eligible for the RoB 2 tool. For example, if '
               'only the post-intervention value analysis is eligible for meta-analysis and is '
               'reported, no selection issue arises even if reported preferentially over baseline '
               "change analysis. Answer 'Yes' or 'Probably yes' if: There is clear evidence (e.g., "
               'from a protocol or analysis plan) that a measurement was analysed in multiple '
               'eligible ways, but data for only one or a subset of analyses is fully reported '
               'without justification, likely selected based on results (e.g., for newsworthiness '
               "or to support a hypothesis). Answer 'No' or 'Probably no' if: Clear evidence shows "
               'all eligible reported results correspond to all intended analyses; or there is '
               'only one possible analysis method; or inconsistent analyses across reports are '
               "explained with reasons unrelated to result nature. Answer 'No information' if: "
               'Analysis intentions are unavailable or not detailed enough, and multiple analysis '
               'methods were possible.'}}


def get_sq_elaboration(domain_id: str, sq_id: str, effect_measure: str = "assignment") -> str:
    """Get SQ elaboration by domain and effect type."""
    lookup_key = f"D2_{effect_measure}" if domain_id == "D2" else domain_id
    return ROB_SQ_ELABORATIONS.get(lookup_key, {}).get(sq_id, "")
