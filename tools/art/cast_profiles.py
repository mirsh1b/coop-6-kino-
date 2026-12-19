"""Original fictional supporting cast. Numbers are asset identifiers, not public identities."""
def profile(gender,height,age,muscle,weight,clothes,hair,brow,eyes,skin,details,**other):
 return dict(gender=gender,height=height,age=age,muscle=muscle,weight=weight,clothes=clothes,hair=hair,brow=brow,eyes=eyes,skin=skin,details=details,**other)
CAST={
'actor04':profile(1.,.46,.51,.64,.59,'male_casualsuit05','short04','eyebrow007','grey','middleage_caucasian_male',{'head/head-square':.45,'chin/chin-width-incr':.34,'nose/nose-width-incr':.32},height_m=1.73,coat='coat04'),
'actor05':profile(1.,.53,.70,.53,.64,'male_casualsuit01','short02','eyebrow011','grey','middleage_caucasian_male',{'head/head-rectangular':.38,'chin/chin-width-incr':.28,'nose/nose-hump-incr':.28,'cheek/cheek-bones-decr':.15},height_m=1.79,coat='coat05',hairtex='grey02',duty=True),
'actor06':profile(0.,.42,.52,.45,.54,'male_casualsuit01','bob02','eyebrow009','brownlight','middleage_caucasian_female',{'head/head-square':.28,'chin/chin-height-incr':.20,'nose/nose-width-incr':.24},height_m=1.64,coat='coat06',duty=True),
'actor07':profile(1.,.58,.26,.38,.38,'male_casualsuit01','short03','eyebrow010','brown','young_asian_male',{'head/head-oval':.35,'chin/chin-width-decr':.30,'nose/nose-point-down':.16},height_m=1.83,coat='coat07',duty=True,race={'caucasian':.45,'asian':.55,'african':0}),
'actor08':profile(0.,.49,.33,.40,.48,'male_casualsuit01','braid01','eyebrow004','deepblue','young_caucasian_female2',{'head/head-heart':.27,'chin/chin-height-incr':.17,'nose/nose-point-up':.26},height_m=1.68,coat='coat08',duty=True),
'actor09':profile(0.,.57,.60,.63,.61,'female_sportsuit01','short01','eyebrow006','brown','middleage_caucasian_female',{'head/head-round':.35,'chin/chin-width-incr':.22},height_m=1.74,coat='coat09'),
'actor10':profile(0.,.59,.48,.53,.42,'male_casualsuit01','bob01','eyebrow002','green','young_caucasian_female2',{'head/head-triangular':.35,'chin/chin-height-incr':.27,'nose/nose-hump-incr':.20},height_m=1.77,coat='coat10',duty=True),
'actor11':profile(1.,.66,.47,.42,.45,'male_casualsuit01','short03','eyebrow009','lightblue','young_caucasian_male2',{'head/head-oval':.31,'nose/nose-point-down':.3,'chin/chin-width-decr':.19},height_m=1.89,coat='coat11',duty=True),
'actor12':profile(1.,.49,.91,.39,.45,'male_casualsuit05','short02','eyebrow011','brownlight','old_caucasian_male',{'head/head-rectangular':.28,'chin/chin-width-incr':.23,'nose/nose-hump-incr':.40},height_m=1.73,coat='coat12',hairtex='silver02'),
'actor13':profile(0.,.44,.78,.43,.58,'female_elegantsuit01','bob02','eyebrow003','grey','old_caucasian_female',{'head/head-round':.35,'chin/chin-height-incr':.22,'nose/nose-width-incr':.19},height_m=1.66,coat='coat13',hairtex='silverBob'),
}
# Min/max sRGB of local cloth recolours, preserving source stitching and folds.
COATS={'coat04':('#343426','#a79c60'),'coat05':('#1b2634','#73818c'),'coat06':('#28343d','#8495a0'),'coat07':('#15202d','#7a8994'),
'coat08':('#192735','#758b91'),'coat09':('#253330','#758c85'),'coat10':('#17212b','#6d8392'),'coat11':('#17242b','#758b99'),
'coat12':('#302e2a','#81765e'),'coat13':('#332c30','#977d82')}
# The five handlers are simultaneous in the shot: different silhouettes, actual
# body fits and clothing layers, not a row of recoloured copies of one worker.
CAST.update({
'actor14':profile(1.,.51,.91,.38,.43,'male_casualsuit03','short01','eyebrow011','brownlight','old_asian_male',{'head/head-oval':.36,'chin/chin-width-decr':.13,'nose/nose-hump-incr':.32},height_m=1.69,coat='coat14',hairtex='silver01',race={'caucasian':.10,'asian':.88,'african':.02}),
'actor15':profile(0.,.42,.84,.38,.57,'female_casualsuit01','long01','eyebrow003','grey','old_caucasian_female',{'head/head-square':.29,'chin/chin-width-incr':.20},height_m=1.58,coat='coat15',hairtex='silverLong'),
'actor16':profile(1.,.51,.53,.74,.72,'male_worksuit01','short04','eyebrow010','brown','middleage_caucasian_male',{'head/head-square':.35,'chin/chin-width-incr':.33},height_m=1.77,coat='coat16'),
'actor17':profile(0.,.57,.32,.54,.43,'female_casualsuit02','braid01','eyebrow006','brown','young_asian_female',{'head/head-oval':.36,'nose/nose-width-incr':.12},height_m=1.75,coat='coat17',race={'caucasian':.08,'asian':.89,'african':.03}),
'actor18':profile(1.,.62,.49,.59,.56,'male_casualsuit06','afro01','eyebrow009','brown','middleage_african_male',{'head/head-rectangular':.31,'chin/chin-height-incr':.18},height_m=1.86,coat='coat18',race={'caucasian':.08,'asian':.07,'african':.85}),
'actor19':profile(1.,.44,.63,.40,.65,'male_casualsuit04','short02','eyebrow007','brownlight','middleage_caucasian_male',{'head/head-round':.45,'chin/chin-width-incr':.18},height_m=1.65,coat='coat19',hairtex='grey02'),
'actor20':profile(0.,.52,.40,.63,.55,'female_sportsuit01','bob02','eyebrow005','grey','young_caucasian_female2',{'head/head-triangular':.25,'chin/chin-height-incr':.18},height_m=1.72,coat='coat20')})
COATS.update({'coat14':('#292d29','#9e9d74'),'coat15':('#553231','#ad8a78'),'coat16':('#273e47','#aeb5a5'),'coat17':('#42382e','#b18a57'),'coat18':('#273c38','#88a693'),'coat19':('#433d41','#ac9896'),'coat20':('#27344b','#8994b7')})
