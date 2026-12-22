"""Private chapter nine. Two fictional adults talk across a flood-control office, not a tactical simulation."""
import pathlib,sys
from field import *
ROOT=pathlib.Path(__file__).resolve().parents[1]
def build():
    b=Episode(9); ID=b.sid
    def E(s,segments,action,guest):
        s['edit']={'action':[[a*1000,z*1000] for a,z in segments],'decisionAction':action,'participation':{'g02':[[a*1000,z*1000] for a,z in guest]}}
    def setinside(q):
        return effect({'inside':q,'outside':'vera' if q=='denis' else 'denis'})
    s=b.scene(1,'Два поста',41)
    b.pair(s,1,0,10,'pump','Крыша из жести сдвигает поток дождя в пустую тележку. Два старших знака на мокрой форме. Лида кладёт на один стол полевую гарнитуру, на другой — схему двух площадок; командиры сами принимают решение.','На второй площадке уровень воды выше отметки краской.','Один из листов уже подписан, но копирка под ним кажется пустой.','На столе две реальные обязанности, а не разные звания.')
    b.pair(s,3,20,31,'pump','Здесь прежде печатали объявления об эвакуации. Павел Ильич пытается открыть внутреннюю папку, Ася принимает ожидающих взрослых. На дисплее перед ней оживает статичная гостевая карточка; Папич держит линию двух площадок, сопоставляет отметки и передаёт место ожидающих.','Виден возврат взрослого за другим человеком, журналистов рядом нет.','Можно увидеть отличающийся номер площадки, а не указание другого игрока.','Ася держит свой канал, пока сходятся отметки.')
    b.pair(s,5,31,41,'pump','Два микрофона не слиты. Один командир может пойти разговаривать в комнату, другой отвечает за людей в двух очередях. Повязка с прошлой главы остаётся на повреждённой руке.','На второй стороне мокрая лампа иногда гаснет.','Здесь счёт людей ещё не завершён.','Командиры остановились, не показывают спор до выбора.')
    liveT=off(state('timur','dead'))
    b.pair(s,7,10,20,'pump','Тимур на своём живом канале. Если в прошлой операции отменили его полевую работу, он остаётся за столом в госпитале; никаких шагов на раненой ноге. Смотрит на светлую полоску, сжимает и разжимает пальцы, наконец договаривает.','У каждого своя линия.','Слышна самостоятельная реакция знакомого человека.','Здесь не учат отвечать как на экзамене.',liveT,'T')
    for seat,options in [('denis',[('timur','M','МАЯК'),('denis','K','КЛЁН')]),('vera',[('asya','R','РЫСЬ'),('vera','V','ВЕГА')])]:
        for who,letter,tag in options:
            # Only the precise 85–90s of this seat's previously recorded middle take.
            for previous in ('safe','wound','loss'):
                cond=allof(state('timur','dead'),F('take.'+seat,who),F('dark.nina',previous))
                b.shot(s,0,10,15,seat,'take-'+letter,'blackout','Оба видят только ранее разрешённую собственную запись отм. 85–90 секунд того же дубля. Тимур реально договаривает, прежде чем чья-либо камера упала.','Крупный заголовок АРХИВ. Отметка белой полосы реальна.','После последних слов воспроизведение остановлено.',cond,'N'+previous+'_Tpre',id='E08.T01.'+letter)
                s['shots'][-1].update(frame='archive',sourceChapter='E08',callSign=tag,sourceTakeId='E08.T01',sourceOffsetMs=85000,insert={'kind':'archive','title':'АРХИВ • ПОСЛЕДНЯЯ ПЕРЕДАЧА','lines':['Запись предыдущей операции.']})
    b.pair(s,9,15,20,'pump','Возвращение к текущему пульту, мёртвый канал не загорается. Лида кладёт ленту с позывным возле пустого гнезда.','Свою гарнитуру держит настоящий командир.','У исходной камеры снята метка живого эфира.','Голос воспоминания больше не повторяется.',state('timur','dead'),'Z')
    b.say(s,10.4,157,'timur','У белой полосы я испугался собственного позывного. Теперь мне легче сказать, что я вижу, а чего нет.','both','radio',when=liveT)
    s['cues'].append(dict(id='E09.S01.AR1',lineId='E08.L027',atMs=12105,visibility='both',speaker='timur',text='Я у белой полосы. Слушаю.',bus='radio',archive=True,when=state('timur','dead')))
    b.say(s,.4,1,'lida','Ваш первый выезд в этом звании. Решение ваше. Здесь старая типография при насосной. На двух площадках ждут люди.')
    asyaObservation=b.line(2,3,'asya','На третьем окне ещё чья-то кружка. Я пересчитаю людей, не кружки. И не закрою площадку одна.','both','radio')
    invite=b.line(3,1,'g02','Помню тот мокрый двор. Отпустили — ушёл ногами. Поэтому звоню сам: обе площадки ещё ждут. Могу остаться на связи с обеими.','both','radio')
    for seat in ROLES:
        b.cue(s,invite,20.2,allof(F('pap.release'),F('pap.defender',seat)),who=seat)
    b.cue(s,invite,20.2,allof(F('pap.release'),off(anyof(*(F('pap.defender',q) for q in ROLES)))))

    b.say(s,20.2,4,'g02','Помню тот мокрый двор. Увезли меня, не запись. У меня один лист с отметкой, могу отдать его лично тому, кто сюда придёт.','both','radio',when=allof(F('pap.release',False),anyof(F('pap.kept'),F('pap.corrected'))))
    b.say(s,20.2,158,'lida','У очевидца один запечатанный лист. Прямого ответа пока нет. Кто уйдёт его сверять, тот оставит свой пост.','both','radio',when=allof(F('pap.release',False),off(F('pap.kept')),off(F('pap.corrected'))))
    b.say(s,32.5,5,'lida','Кто восстанавливается после навеса, получает штабной микрофон. Это такой же командный пост.')
    dl=[b.option(6,2,'denis','D1','Войти к ожидающему мастеру','Я поговорю с мастером, вы меня услышите.',when=off(state('denis','wounded'))),b.option(7,2,'denis','D2','Вести внешнюю координацию','Беру связь двух наружных групп. Не закрою вызов без ответа.')]
    vl=[b.option(8,2,'vera','V1','Принять координацию у выхода','Буду вести наружные группы. Камеру у выхода оставьте со мной.'),b.option(9,2,'vera','V2','Пойти на разговор внутрь','Войду к мастеру. Не выключайте наружный канал.',when=off(state('vera','wounded')))]
    c1=b.dec(s,1,'Какой пост вы можете принять?',dl,'Где принять свою часть операции?',vl)
    # If two healthy officers choose identical posts, the duty clearance decides, not owner/host.
    winsD=anyof(state('vera','wounded'),allof(off(state('denis','wounded')),anyof(allof(A('denis','D1'),A('vera','V1')),allof(A('denis','D1'),A('vera','V2'),off(F('clearance','vera'))),allof(A('denis','D2'),A('vera','V1'),F('clearance','denis')))))
    s['outcomes']=[route('E09.S02D',winsD,setinside('denis')),route('E09.S02V',{},setinside('vera'))];E(s,[(0,18),(22,36)],False,[(20,41)])
    signals=['Ты куртку из машины забрал?','У нас опять принтер жуёт бумагу.','Не забудь вернуть термос.']
    b.fx(s,.55,51) # open runoff into the shallow zinc cart, receding as the two cameras approach their tables.
    c2resp=[]
    for i,inside in enumerate(ROLES):
        outside=ROLES[1-i]; sid='E09.S02'+('D' if i==0 else 'V');s=b.scene(sid,'С двух сторон двери',47);base=20+30*i
        def pov(a,z,idx,d,v,mark,last):
            b.pair(s,idx,a,z,'pump',mark,d if i==0 else v,v if i==0 else d,last,variant='I'+inside[0].upper())
        pov(0,15,1,'За стеклом двое взрослых; мастер встал в проход. Ему страшно, он не выпускает командира.','На часах на стене другая минута, видна Ася возле группы.','С первых секунд виден источник: сам очевидец передаёт отметку или адресует посреднику конверт, пока на соседней площадке прежний лист перестают считать общим. Герой проходит из общего холла в печатную. Павел Ильич закрывает дверь и остаётся между ней и командиром. Без оружия и приёмов. Второй, в том числе при ранении, видит внешнюю камеру со своего поста.','Слышна только та часть разговора, которая дошла до наружной гарнитуры.')
        pov(15,32,3,'За спиной мастера стекло запотело до пояса; рядом сидит дезориентированный взрослый.','Гость видит время сообщения, но не момент, когда снимали. На раме пошла вода.','Павел прячет мятую бумагу в карман. Камера Папича статична; он сам забирает отметку из двух колонок, сверяет обрезанный час, остаётся в линии, пока второй гость сравнивает его с настенными часами.','Факты на внешнем и внутреннем каналах дополняют друг друга.')
        pov(32,47,5,'У стола достаточно места, чтобы присесть рядом с человеком, но пройти мимо мастера нельзя.','Два наружных голоса ждут отдельных ответов своего командира.','Павел слышит внутреннего игрока, но не второго. Внешний командир видит метку мокрого шва, ждёт реально выбранного обращения. Без демонстрации скрытых альтернатив.','Пауза — живое дыхание и слушание, без повторного закрытия двери.')
        b.reply(s,c1,.2,6)
        b.say(s,13,base,'older','Не уходите. Сначала вы услышите меня. В прошлый раз в списке уже всех вывели. А я сидел рядом с тем, кого забыли. Я дверь не открою.')
        b.say(s,24.3,base+1,'g13','Время на картинке — это время отправки. В момент съёмки часы над окном стояли. Можно сравнить две отметки, но не заменить одну другой.','both','radio')
        b.say(s,35,base+2,'g02','По старой метке я дошёл до стекла, не до людей. Держу свой экземпляр. Надо — дождусь ответа с наружной площадки.','both','radio',when=allof(off(F('pap.release')),anyof(F('pap.kept'),F('pap.corrected'))))
        b.say(s,35,159+i*3,'lida','После первого распоряжения посредник привёз фрагмент. На нём одна отметка. Второй придётся заниматься отдельно.',outside,'radio',when=allof(off(F('pap.release')),off(F('pap.kept')),off(F('pap.corrected'))))
        b.say(s,35,160+i*3,'g02',('Я хотел вернуть запись Климову. Зорина, сейчас Климов не может говорить; оригинал с двумя временами отдаю вам.' if i==0 else 'Я хотел вернуть запись Зориной. Климов, пока Зорина не может говорить, оригинал с двумя временами отдаю вам.'),outside,'radio',when=allof(F('pap.release'),F('pap.defender',inside)))
        b.say(s,35,161+i*3,'g02','Тот второй звон я запомнил. Здесь мой оригинал с обеими отметками, а не пересланная картинка.',outside,'radio',when=allof(F('pap.release'),off(F('pap.defender',inside))))

        inner=[b.option(base+3+j,sid,inside,'S'+str(j+1),t,t,'both','radio',F('signal',j+1),True,'Обычная домашняя фраза, без нажима.') for j,t in enumerate(signals)]
        inner += [b.option(base+6,sid,inside,'P','Сказать, что видите','Я у стола. Со мной мастер и ещё человек. Меня пока не выпускают.','both','radio',relay=True),b.option(base+7,sid,inside,'W','Попросить минуту тишины','Дайте мне минуту. Я хочу послушать, что он скажет.','both','radio',relay=True)]
        outer=[b.option(base+8,3,outside,'READ','Принять обращение как просьбу о помощи','Принято. Оставляю помощь поблизости, без объявления по залу.','both','radio'),b.option(base+9,3,outside,'ASK','Переспросить, что происходит','Подтверди, кто рядом. Ничего не буду додумывать за тебя.','both','radio'),b.option(base+10,3,outside,'LITERAL','Не менять обычный порядок','Принято. Оставляю обычный порядок, пока ждём следующий доклад.','both','radio')]
        args=('Как заговорить снаружи?',inner,'Что предпринять после услышанного?',outer) if i==0 else ('Что предпринять после услышанного?',outer,'Как заговорить снаружи?',inner)
        c=b.dec(s,2,*args,order=inside+'First');c2resp.extend((who,code,lid,prop,inside) for who,code,lid,prop in b.options[c] if not prop['relay'])
        sent=anyof(*(A(inside,'S'+str(j)) for j in (1,2,3))); s['rules']+=[rule(sent,effect({'signal.sent':True})),rule(allof(sent,A(outside,'READ')),effect({'signal.recognised':True})),rule(allof(anyof(sent,A(inside,'P')),A(outside,'ASK')),effect({'channel.checked':True}))]
        s['outcomes']=[route(ID(3))];E(s,[(0,44)],True,[(0,47)])
    s=b.scene(3,'Два списка',50)
    def spatial(s,n,a,z,mark,insideview,outsideview,last):
        for i,inside in enumerate(ROLES):
            b.pair(s,n+i*2,a,z,'pump',mark,insideview if i==0 else outsideview,outsideview if i==0 else insideview,last,F('inside',inside),'I'+inside[0].upper())
    spatial(s,1,0,18,'В первые пять секунд на планшете выходит только что проверенная гостем отметка; отправка заставляет наружный пост реально переложить лист во вторую стопку. Мастер медленно присаживается. Через стекло внешняя камера видит руку напарника рядом с совершенно другим человеком, а не рядом с дверью.','Человек за столом дышит часто, мастер держит тетрадь.','Тёмная волна пересекла белый подоконник.','На площадку выходит экипаж 17 либо остаётся на прежнем месте.')
    spatial(s,5,18,38,'Внешний гость остаётся на собственной площадке; при свободном контакте передаёт два счёта сам, иначе держит один лист на выдачу. Дуров показывает только свою статичную карточку и время на снимке.','Мастер впервые видит, что за ним действительно записывают.','Ася не может одновременно держать людей и идти за вторым журналом.','На схеме две площадки остаются разными.')
    spatial(s,9,38,50,'За туманным окном приклеенная буква отслаивается. Ася ждёт, пришлют ли смену; внутри мастер ждёт, поверят ли ему без подписи.','Мастер предлагает сверить имена, а не оправдать подпись.','На стене исходная отметка становится ниже воды.','Отреагировать может каждый, но не с чужого места.')
    for who,code,lid,prop,inside in c2resp:b.cue(s,lid,.3,allof(F('inside',inside),F('E09.C02.'+who,code)))
    concern=b.line(80,3,'older','Знаете, почему я встал у двери? Вы бы ушли с этим красивым числом. Теперь мне стыдно и всё ещё страшно. Рядом со мной человек.')
    for seat in ROLES:
        b.cue(s,concern,7,F('inside',seat),who=seat);b.cue(s,asyaObservation,7,F('inside',ROLES[1-ROLES.index(seat)]),who=seat)

    b.say(s,18.6,81,'marina','Семнадцатый здесь. Вы тогда назвали нашу работу нашей. Свою отметку оставили, на вторую площадку вышли вместе.','both','radio',when=F('crew17','ally'))
    b.say(s,18.6,82,'gleb','Семнадцатый слышит. Тогда вы забрали весь отчёт себе; я останусь на своём участке. Не отмечайте нас как прибывших ко второму.','both','radio',when=F('crew17','betray'))
    b.say(s,18.6,83,'marina','Семнадцатый на своём участке. Мы спорили об отчёте. Назовите конкретное место, не будем ждать отдельной славы.','both','radio',when=F('crew17','rival'))
    b.say(s,30,84,'g02','У меня оба конца линии. Тогда вы меня не развернули у машины. Сейчас, если прикажете, две разные группы получат мои два времени сразу.','both','radio',when=F('pap.release',True))
    b.say(s,30,85,'g02','За поправку спасибо. Но тогда меня всё-таки увезли. Приду с листом к одному человеку. Пусть он сверит сам, прежде чем передаст другим.','both','radio',when=allof(F('pap.release',False),F('pap.corrected')))
    b.say(s,30,86,'g02','Тогда в машине я спорил даже не с вами, а с готовым бланком. Дам свою отметку при встрече. Второй лист ищите отдельно.','both','radio',when=allof(F('pap.release',False),off(F('pap.corrected'))))
    b.say(s,41.5,87,'g13','На одном листе размыт край шрифта. Не две одинаковые копии: то, что исчезло на втором, уцелело у очевидца.','both','radio')
    rows={};pref={'denis':'Д','vera':'В'}
    for i,seat in enumerate(ROLES):
        base=90+i*10; IN=F('inside',seat);OUT=F('outside',seat)
        rows[seat]=[
          b.option(base,4,seat,'LISTEN','Дать мастеру договорить','Я останусь, пока вы не назовёте всех. Начните с того, кто сидит рядом.',when=IN),
          b.option(base+1,4,seat,'HELP','Помочь человеку рядом','Сперва побуду с человеком у стола. Вы сами расскажете, я услышу.',when=IN),
          b.option(base+2,4,seat,'SIGN','Самому проверить список','Мне нужен список без готовой строки. Вы напишете сами, а я подпишу, что услышал.',when=IN),
          b.option(base+3,4,seat,'TWO','Связать одновременно две группы','Передайте оба времени двум площадкам сразу. Свободного человека отправьте к Асе.','both','radio',allof(OUT,F('pap.release'))),
          b.option(base+4,4,seat,'CHECK','Лично сверить один лист и отправить второго','Сверяю первый лист лично. Другому посту перезвоню сам, пусть не остаётся без человека.','both','radio',OUT),
          b.option(base+5,4,seat,'CREW','Передать проверку экипажу 17','Семнадцатый, сверьте обе площадки. Моей группе ждать у прежнего входа.','both','radio',OUT)]
    c3=b.dec(s,3,'Что сделать со своего поста?',rows['denis'],'Чему довериться на своём посту?',rows['vera'])
    for seat in ROLES:
        s['rules']+=[rule(A(seat,'TWO'),effect({'rescue.support':True,'asya.relieved':True,'teams.double':True},[event('E09.COM.'+seat,'command',seat,'two')])),
          rule(allof(A(seat,'TWO'),state('timur','healthy')),effect({'teams.secondWorker':'timur'})),
          rule(allof(A(seat,'TWO'),off(state('timur','healthy'))),effect({'teams.secondWorker':'lida'})),
          rule(A(seat,'CHECK'),effect({'manual.check':True,'rescue.support':True},[event('E09.CHK.'+seat,'humane',seat,'check')])),
          rule(allof(A(seat,'CHECK'),anyof(F('clock.ok'),F('reserve.verified'),F('pap.corrected'))),effect({'asya.relieved':True})),
          rule(allof(A(seat,'CREW'),anyof(F('crew17','ally'),allof(F('crew17','rival'),F('signal.recognised')))),effect({'rescue.support':True,'asya.relieved':True})),
          rule(anyof(A(seat,'HELP'),A(seat,'LISTEN')),effect({'master.heard':True})),rule(A(seat,'HELP'),effect({'asya.relieved':True,'asya.withdrawn':True}))]
    for seat in ROLES:
        other=ROLES[1-ROLES.index(seat)];s['rules'].append(rule(allof(A(seat,'SIGN'),anyof(A(other,'CHECK'),A(other,'TWO'))),effect({'screenshot.verified':True})))
    s['outcomes']=[route(ID(4))];E(s,[(0,47)],True,[(0,50)])
    s=b.scene(4,'Голос у стекла',52)
    spatial(s,1,0,20,'Выбранная помощь физически переходит к тому, у кого пустая левая рука. Мастер отходит от двери, не исчезает. Герой внутри пытается разглядеть напарника сквозь воду.','К тёмному проёму подползает вода; рама над ним осела.','Ася у последнего взрослого, на раме выставляется контрольная белая черта.','Спор о бумаге ограничен временем кадра, выбор не на скорость.')
    for i,(tag,cond,mark) in enumerate([('A',F('teams.double'),'По двум разным каналам приходят разные счёты. Не покидая своих мест, взрослые группы выносят по синему листу; помощник приходит к Асе. Папич сам подтверждает возврат со второй площадки.'),('B',allof(off(F('teams.double')),F('manual.check')),'Для сверки командир вынужден оставить часть координации и принести один лист. Независимый второй пост остаётся без прямой отметки, пока гостевой очевидец ждёт на другой стороне.'),('C',allof(off(F('teams.double')),off(F('manual.check')),F('rescue.support')),'Двое сотрудников 17-го переглядываются и берут обе отметки; это их собственный подтверждённый приезд. Гость сверяет время у окна, а не играет спасателя чужой смены.'),('D',allof(off(F('teams.double')),off(F('manual.check')),off(F('rescue.support')),off(F('asya.withdrawn'))),'Из-за пустого места слева Ася всё ещё одна у списка. Экипаж 17 не обещал второй площадки; его автомобиль не появляется, как будто ответил. Очевидец сохраняет окно связи, не выдавая одну отметку за две.'),('E',allof(off(F('teams.double')),off(F('manual.check')),off(F('rescue.support')),F('asya.withdrawn')),'Командир внутри самостоятельно поддержал отставшего взрослого, и тот вышел с последней группой. Ася физически отходит от мокрого шва со своим реестром. Её место свободно, но присланного извне сотрудника у другого окна по-прежнему нет. Папич остаётся с открытой связью.')]):
        b.pair(s,5+i*2,20,36,'pump',mark,'Камера видит, сколько людей действительно дошло.','Воды больше; действительная помощь или её отсутствие подтверждается в кадре.','Старая подпись не становится новым фактом.',cond,tag)
    spatial(s,15,36,52,'Горизонт у внутренней двери начинает крениться. Командир снаружи оставляет мокрый журнал и протягивает руку к стеклу. Между напарниками всё ещё перегородка.','Видна щель над головой и рука другого командира за стеклом.','Видно, что мастер добровольно открыл дверь, но полотно тяжело село. Ася держит предыдущую группу.','До решения понятны и опасное место, и возможность дождаться людей.')
    b.reply(s,c3,.15,7)
    b.say(s,15,110,'older','Открываю. Вы не должны остаться здесь из-за меня. У самой низкой двери вода забирает пол под ногами.')
    p1=b.line(111,4,'g02','Две отметки получил обратно из разных рук. Передаю лично, ни одного ожидающего не посчитал второй раз.','both','radio')
    p2=b.line(112,4,'g02','Эта одна отметка моя. Вторая пока другой рукой не подтверждена. Скажу ещё раз, если исчезнет связь.','both','radio')
    desk=b.line(167,4,'lida','Второй пост беру из штаба. На моём пульте обе реальные отметки. Никого из недоступных в поле не отправляю.','both','radio')
    g1=b.line(165,4,'g13','Метка на оригинале и край снимка совпали. В общий чат ушла учебная копия, не новый отчёт. Теперь это можно проверить.','both','radio')
    g2=b.line(166,4,'g13','Оригинал и снимок никто не сопоставил. Не буду подписывать красивую догадку, даже если на неё уже поставили реакции.','both','radio')
    for seat in ROLES:
        b.cue(s,p1,23.8,allof(F('outside',seat),F('inside',ROLES[1-ROLES.index(seat)]),F('teams.double'),F('teams.secondWorker','timur')),who=seat)
        b.cue(s,desk,23.8,allof(F('outside',seat),F('inside',ROLES[1-ROLES.index(seat)]),F('teams.double'),F('teams.secondWorker','lida')),who=seat)
        b.cue(s,p2,23.8,allof(F('outside',seat),F('inside',ROLES[1-ROLES.index(seat)]),off(F('teams.double'))),who=seat)
        b.cue(s,g1,23.8,allof(F('inside',seat),F('screenshot.verified')),who=seat)
        b.cue(s,g2,23.8,allof(F('inside',seat),off(F('screenshot.verified'))),who=seat)

    b.say(s,32.6,113,'asya','Со мной уже человек, я отхожу от проседающего края. Держите со мной связь до самой двери.','both','radio',when=F('asya.relieved'))
    b.say(s,32.6,114,'asya','У меня ещё нет смены. Мы у проседающего края. Если уйдёте дальше, с моей стороны никого больше не будет.','both','radio',when=off(F('asya.relieved')))
    b.say(s,43,115,'lida','Порог на камере ниже воды. Можно остаться с людьми либо ждать тех, кто действительно дошёл. Готовый список не заменит рук.','both','radio')
    b.fx(s,17.45,54) # common service gate meets its padded end stop (78 degrees) in either station.
    rows={}
    for i,seat in enumerate(ROLES):
        base=120+i*10;IN=F('inside',seat);OUT=F('outside',seat)
        rows[seat]=[b.option(base,5,seat,'STAY','Остаться у человека, в стороне от низкой двери','Здесь рядом со мной человек. От двери отойдём вместе.',when=IN),
         b.option(base+1,5,seat,'RETURN','Самому вернуться к низкому порогу','Я у порога. Вижу твою руку за стеклом.',when=IN),
         b.option(base+2,5,seat,'HOLD','Остановить очередь, дождаться подтверждения',('Остановил' if seat=='denis' else 'Остановила')+' очередь. Я здесь, не отключайся.',when=OUT),
         b.option(base+3,5,seat,'MOVE','Продолжить вывод у низкого порога','Продолжаем вывод у нижней двери. Я иду к тебе.',when=OUT)]
    c4=b.dec(s,4,'Как закончить свою часть эвакуации?',rows['denis'],'Как встретить следующую группу?',rows['vera'])
    # These are decisions, not deaths: both really speak and see the attempted help in the following scene.
    for seat in ROLES:
        other='vera' if seat=='denis' else 'denis'
        risk=allof(A(seat,'RETURN'),A(other,'MOVE'))
        s['rules']+=[rule(allof(risk,off(F('rescue.support'))),effect({'lead.result':'loss','lead.subject':seat})),
                     rule(allof(risk,F('rescue.support')),effect({'lead.result':'wound','lead.subject':seat})),
                     rule(allof(A(seat,'MOVE'),off(F('asya.relieved'))),effect({'asya.cause':'loss'})),
                     rule(allof(A(seat,'MOVE'),F('asya.relieved'),off(F('asya.withdrawn'))),effect({'asya.cause':'wound'}))]
    s['outcomes']=[route(ID(5))];E(s,[(0,50)],True,[(6,52)])
    s=b.scene(5,'На пороге',18)
    spatial(s,1,0,8,'Последние ответы реально звучат до обвала. Оба делают попытку помочь: внутри протягивают ладонь из-за стекла, снаружи приносят свет. Поддержка по связи называет человека, которому передали свет.','Отчётливо видна протянутая рука напарника с другой стороны.','Если внешний командир в штабе, у него открыта живая камера того, кого он только что попросил помочь; своё действие он подтверждает лично.','Ответы не закрывает выключившаяся трансляция.')
    variants=[('L',F('lead.result','loss'),'Мокрая рама уходит вниз до выпрямленной руки; камеру внутреннего командира опрокидывает на мокрую бумагу. Спасатель достигает плеча, остаётся с человеком до прихода медика. Тёмный след на рукаве, крови на руке и мокром полу не перемещать между планами.'),('W',F('lead.result','wound'),'Та же рама цепляет рукав. На этот раз пришедший сотрудник принимает вес вместе с напарником, за стеклом видно лицо живого раненого, медик помогает им сесть. Повязка и след на полу остаются.'),('S',off(anyof(F('lead.result','loss'),F('lead.result','wound'))),'Мастер и командир отступают от низкой двери или дожидаются помощи. Падающая рама ударяет только по бумаге. Наружный командир дотягивается до живой руки или видит её на своей линии; выходит последний человек.')]
    for i,(tag,cond,mark) in enumerate(variants):b.pair(s,5+2*i,8,18,'pump',mark,'Видна вторая сторона попытки помощи; чужой выбор не показан текстом.','Движение с противоположного места: физическая помощь и её предел.','Горизонт или рукав остаются в этом состоянии для следующей сцены.',cond,tag)
    b.reply(s,c4,.1,4.4)
    b.say(s,10.5,140,'asya','Со мной остался один. Не закрывай журнал.','both','radio',direction='Негромкое сообщение, бережно, без крика.')
    b.fx(s,9.64,53,when=off(anyof(F('lead.result','loss'),F('lead.result','wound'))))  # Small frame and wet leaf meet at the existing physical contact.
    # Same visible cart/gutter as the opening, quieter from under the canopy.
    # Bind this to the existing filmed S plan only, never to the still-unseen next result.
    ordinary_rain=off(anyof(F('lead.result','loss'),F('lead.result','wound')))
    b.fx(s,8,52,when=ordinary_rain)
    s['rules']=[rule(F('asya.cause','loss'),effect({'pump.asya':'loss','last.asya':'E09.L140'},[event('E09.A','loss','both','asya')],{'asya':'dead'})),rule(F('asya.cause','wound'),effect({'pump.asya':'wound'},[event('E09.A','rescue','both','asya')],{'asya':'wounded'})),rule(off(anyof(F('asya.cause','loss'),F('asya.cause','wound'))),effect({'pump.asya':'safe'},[event('E09.A','rescue','both','asya')]))]
    outs=[]
    for i,seat in enumerate(ROLES):
        cond=lambda result:allof(F('lead.result',result),F('lead.subject',seat))
        outs += [route(ID(6),cond('loss'),effect({'last.'+seat:f'E09.L{121+i*10:03}','handoff.seat':seat},[event('E09.MAIN','loss','both',seat)],{seat:'dead'},{seat:'available'})),route(ID(6),cond('wound'),effect({'hospital':seat},[event('E09.MAIN','rescue','both',seat)],{seat:'wounded'}))]
    s['outcomes']=outs+[route(ID(6),{},effect({'lead.result':'safe'},[event('E09.MAIN','rescue','both','pump.occupant')]))];E(s,[(0,18)],False,[(0,10)])
    s=b.scene(6,'Кому остаётся линия',32)
    for i,(tag,cond,mark) in enumerate([('S',F('pump.asya','safe'),'Ася выводит последнего взрослого в сухое место. За ней остаётся настоящая мокрая дорожка; она записывает для матери, когда вернётся.'),('W',F('pump.asya','wound'),'Из-под мокрых листов видно плечо Аси; медик на её стороне, человек из очереди держит её пластинку в сухом чехле. Она жива, но не назначается на смену.'),('L',F('pump.asya','loss'),'Рама отгораживает Асю от её последнего человека. Марина с Глебом дотягиваются до плеча. Медик выходит с мокрым чехлом и останавливается; её реальная камера закрывается, не звучит новый доклад от неё.')]):
        b.pair(s,1+i*2,0,10,'pump',mark,'Камера переходит на живого свидетеля, если прежний носитель погиб.','Врач слышит наружную связь и подтверждает отдельно.','После выбора крупно видна физическая цена второй работы.',cond,tag)
    n=7
    for seat in ROLES:
        for who,desc in [('timur','Тимур принимает свой «Маяк», не чужой позывной. У него живое окно у следующей машины.'),('asya','Ася принимает свою «Рысь»; её сведения о второй очереди останутся только на её новом рабочем месте.'),('lida','Оба полевых сотрудника недоступны. Лида садится за свой микрофон в штабе: перед ней оригиналы двух разных ведомостей.')]:
            b.pair(s,n,10,32,'pump',desc+' Гость держит линию до отметки о последнем эвакуированном и лично передаёт лист живому сотруднику. Вторая гарнитура остаётся прежней.','Передача происходит через руки и рабочее место, не через меню класса.','Место погибшего не заполняется новым человеком из ниоткуда.','Ни одной новой реплики или активной камеры погибшего.',allof(F('handoff.seat',seat),actor(seat,who)),seat[0].upper()+who[0].upper());n+=2
    b.pair(s,n,10,32,'pump','Оба первоначальных командира сохраняют собственную связь. При ранении одного медик выводит в госпиталь, но гарнитуру подключает к его телефону; Папич передаёт отметку о последнем эвакуированном.','Повязки не исчезают при монтажной склейке.','Гость ждёт фактического подтверждения, затем гаснет его статичный экран.','До финальной операции оба продолжают работать.',off(anyof(F('handoff.seat','denis'),F('handoff.seat','vera'))),'B')
    b.say(s,.4,141,'marina','Врач подтвердил: Ася погибла. Я принесу её матери чехол; последнее сообщение записано без повтора.','both','radio',when=F('pump.asya','loss'))
    b.say(s,.4,142,'marina','Ася с медиком. Я получила её чехол; оставлю под рукой, пока сама не попросит.','both','radio',when=F('pump.asya','wound'))
    b.say(s,.4,143,'asya','Последний вышел. Удивительно, чехол сухой. Мама спросит с меня пластинку раньше, чем я сниму куртку.','both','radio',when=F('pump.asya','safe'))
    b.say(s,10,144,'lida','Врач подтвердил гибель Дениса. Оставьте его микрофон на столе. Открываю другой рабочий канал.','both','radio',when=allof(state('denis','dead'),F('lead.result','loss'),F('lead.subject','denis')))
    b.say(s,10,145,'lida','Врач подтвердил гибель Веры. Её позывной закрываю. Другому сотруднику отдаю его собственную связь.','both','radio',when=allof(state('vera','dead'),F('lead.result','loss'),F('lead.subject','vera')))
    b.say(s,10,146,'lida','Врач увозит раненого командира в госпиталь. Связь с рабочим столом оставляем; решение всё ещё за вами.','both','radio',when=F('lead.result','wound'))
    b.say(s,10,147,'older','Я теперь сам скажу тем людям, что сделал у двери. Вы не обязаны делать это за меня. А за то, что выслушали, спасибо.',when=F('lead.result','safe'))
    first_private=len(s['cues']); private_calls=[]
    for i,seat in enumerate(ROLES):
        for j,(who,t) in enumerate([('timur','Это Маяк. У меня другая камера и свой список. Вызов не закрываю.'),('asya','Это Рысь. Здесь мой список площадки. Я отвечаю за собственный канал.'),('lida','Это диспетчерская. Полевую камеру не изображаю: у меня сводка и два ответа с места.')]):
            voice=b.say(s,21.5,150+i*3+j,who,t,seat,'radio',when=allof(F('lead.result','loss'),F('handoff.seat',seat),actor(seat,who)),owner=who)
            private_calls.append(voice)
    b.say(s,21.5,156,'g02','Второй лист на столе. Номер один не означает, что человека вывели первым. Проверьте копирку под исходным нарядом.','both','radio',when=allof(off(anyof(state('denis','dead'),state('vera','dead'))),off(F('lead.result','loss'))))
    # The real hand bottoms this key at the already-issued private cue onset.
    # Copy the voice's exact owner, visibility and predicate, then keep every
    # old cue in its old order and the actual voice last on that channel.
    first_new=len(s['cues'])
    for v in private_calls:
        b.fx(s,v['atMs']/1000,55,seat=v['visibility'],when=v['when'])
        s['cues'][-1]['ownerCharacter']=v['ownerCharacter']
    key_contacts=s['cues'][first_new:]; del s['cues'][first_new:]
    s['cues'][first_private:first_private]=key_contacts
    s['outcomes']=[route('E10.S01')];E(s,[(0,19)],False,[(10,31)])
    return b
if __name__=='__main__':build().write(pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
