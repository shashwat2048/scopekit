"""Explainable routing hints. No network, LLM, prompt storage or task execution."""
import re
from .skills import CARDS
from .frontend import REFERENCES, references, signals

MODES = ("quick", "standard", "investigation", "architecture", "design", "debugging", "audit", "readiness")
MODE_DEFAULT = {"architecture":"architect","design":"designer","debugging":"diagnose",
                "audit":"ss-review","investigation":"how","readiness":"delivery"}

MONEY = (r"wallets?|payments?|billing|ledger|refund\w*|charg(?:e[ds]?|ing)|debit\w*|"
         r"finance|monetary|money|settlement\w*|credits?|credit(?:ed|ing)|deduct\w*")
REPLAY = r"retr(?:y(?:ing)?|ies|ied)|redeliver\w*|replay\w*|idempoten\w*"
CHANGE = (r"add|write|modify|change|edit|update|replace|rename|refactor|fix|patch|correct|"
          r"repair|resolve|implement|create|build|extend|remove|delete|apply|improve|address|remediate")
FOLLOWUP = re.compile(r"(?:\b(?:and|then|also|please)\s+|[,;.]\s*)(?:also |then )?(?:"+CHANGE+r")\b")
PROJECT_MAP = r"map (?:of )?(?:the |this |my |our |a )?(?:repo(?:sitory)?|project|codebase)"
COPY_LIMIT = (r"\b(?:(?:do not|don.t) (?:change|edit|rewrite)|without touching|"
              r"without (?:making )?(?:any )?(?:edits?|changes?) to) (?:the )?(?:copy|content|text|wording)\b")


def direct_result(reason, readonly, high=False, lookup=False, names=()):
    """A location or a local answer needs no layer or design discovery."""
    checks = ["Read only. Cite evidence and gaps." if readonly else "Verify the affected behavior."]
    if lookup:
        checks.append("Confirm the owning symbol and actual test assertions before inferring coverage.")
    return dict(mode="investigation" if readonly else "quick",
                risk="high" if high else "normal" if readonly else "low",
                read_only=readonly, skills=["repo-map"] if lookup and "repo-map" in names else [],
                reasons=[reason], checks=checks, guides=[], resources=[])


def route(task, names=None, paths=(), mode=None, manual=None, stack=None):
    names = set(CARDS if names is None else names)
    t = task.lower().strip()
    if not t and not manual:
        raise ValueError("Provide a short non-sensitive task description.")
    def has(pattern, text=None):
        return bool(re.search(r"\b(?:" + pattern + r")\b", t if text is None else text))
    f = " ".join(str(p).lower().replace("\\","/") for p in paths)
    # Honor multiple explicit skills. Paths and unknown client commands are not workflows.
    requested = list(dict.fromkeys(x for x in re.findall(r"(?:^|\s)[/$]([a-z0-9-]+)(?=\s|[,.:]|$)", t) if x in CARDS))
    if not requested:
        direct = re.match(r"^(?:please\s+)?use\s+(ss-frontend|ui-review|designer|animator|design-library)\b", t)
        if direct: requested = [direct[1]]
    if manual:
        requested = [manual]
    absent = [k for k in requested if k not in names]
    if absent:
        raise ValueError("Unavailable workflow in this profile: " + ", ".join(absent))
    if requested: manual=requested[0]
    # A requested reviewer is a stage. Its name alone must not turn a build into an audit.
    t = re.sub(r"(?<!\S)[/$](?:ui-review|ss-review|security-review)\b", " ", t)
    t = t.replace("websitecontent", "website content")
    t, hints = references(t)
    recipes,visual_tools,figma,visual = signals(t)
    account_loss = has(r"(?:delete|remove|erase) (?:(?:my|your|their|an|the|user) )?accounts?"
                       r"(?! (?:icon|button|link|label|page|menu|tab|settings|section))|account deletion")
    account_loss = account_loss or has(
        r"(?:add|create|implement|wire up|enable) (?:a |the )?(?:delete|erase) account (?:button|link|action)")
    access = has(r"(?:admin|staff|ownership|permission|access|role) checks?|bypass (?:the )?(?:admin|staff|auth|access|permissions?)")
    sensitive = account_loss or access or has(r"permissions?|passwords?|secrets?|security|authentication|auth|authorization|oauth|tenant|access control|roles?|login|csrf|session (?:cookie|token|fixation|store)|privacy|token leak")
    # Disambiguate media attribution without hiding a separate wallet or payment signal.
    finance_text = re.sub(r"\b(?:movie|film|closing|opening|(?<!-)end) credits\b", " ", t)
    money = has(MONEY, finance_text) or bool(re.search(r"(?:^|[/ ._-])(?:"+MONEY+r")(?=[/ ._-]|$)", f))
    money = money or has(r"(?:discount|promo|coupon) codes?")
    # A separate presentation change must not mask a schema change in the same request.
    columns = any(
        has(r"(?:add|drop|rename|alter|remove) (?:\w+ ){0,3}columns?", clause)
        and (has(r"sql|database|schema|alter table|drop column", clause)
             or (has(r"table", clause) and not has(r"ui|css|html|dashboard|screen|grid|layout|component|page", clause)))
        for clause in re.split(r"[,;]|\b(?:and|then)\b", t)
    )
    data = money or account_loss or columns or has(REPLAY) or has(r"concurren\w*|race(?:s| condition)?|charge\w*|webhooks?|duplicate (?:event|order|write|job)s?|deadlocks?|migration\w*|schema|backfill|transaction\w*|data loss|oversell\w*")
    destructive = account_loss or has(r"destructive|drop table|delete (?:all|data)|production|deploy\w*|rollout|rollback")
    pathrisk = bool(re.search(r"(?:^|[/ ._-])(migrations?|billing|payments?|auth|permissions|secrets|ledger|security)(?:[/ ._-]|$)", f))
    high = data or sensitive or destructive or pathrisk
    ui = visual or has(r"css|html|ui|ux|style|button\w*|forms?|screen\w*|client|browser|navbar|pages?|layout|website|site|frontend|front.end|react|tailwind|next\.?js|components?|responsive|dashboard|mobile|navigation|accessibility|a11y|seo|og image|favicon|focus ring|modal|interface|typography|landing page|visual|animation\w*|motion|kiosk") or bool(re.search(r"\.(?:tsx|jsx|css|vue|svelte|html)(?: |$)|(?:^|[ /])(?:ui|web|frontend|components)/",f))
    be = has(r"back.end|backend|apis?|server|rest endpoint|endpoints?|graphql|django|database|data model|worker\w*|queues?|postgres\w*|celery|redis|cache|sql|serializer\w*|grpc|microservice\w*|cloud function|webhook\w*|kafka|orm|n\+1|rate limit\w*") or bool(re.search(r"(?:^|[ /])(?:api|server|backend|models|views|workers|migrations|serializers|tasks)(?:/|\.)",f))
    be = be or columns or account_loss
    if ((be or data or pathrisk) and not ui) or has(r"logs?|stack trace"):
        hints = []
    ui = ui or bool(hints)
    both = has(r"full[ -]?stack|end.to.end|across (?:both|layers)|wire .* to .*api") or (ui and be)
    context = "ss-fullstack" if both else "ss-frontend" if ui else "backend-systems" if be or data or pathrisk else None
    review = has(r"review|audit|critique|check (?:the )?diff|look for gaps|inspect (?:this |the )?(?:diff|pr)|roast|assess")
    followup = bool(FOLLOWUP.search(t.removeprefix("please ")))
    # A conjunction inside a question may describe a second action, not an edit request.
    access_question = access and has(r"^(?:can|could|may|is|are|does|would)(?! you )")
    single_question = t.endswith("?") and "?" not in t[:-1]
    if (access_question or has(r"^should (?:i|we)")) and (
            single_question or ("?" not in t and not has(r"then|please"))):
        followup = False
    if access_question and not followup:
        review = True
    inquiry = has(r"^(?:please )?(?:explain|(?:just )?tell me what|what (?:does|is)|why|how (?:does|is)|check (?:if|whether)|can (?:this|these|two)|find (?:out|whether|the cause))")
    inquiry = inquiry or access_question or has(
        r"should (?:i|we)|draw me (?:a |the )?diagram|"
        r"help me break (?:it|this|that) down|tell me what.s confusing")
    lookup = has(r"^(?:please )?(?:find|locate|show me|(?:create a )?"+PROJECT_MAP+r"|"
                 r"(?:show|list) (?:the |all |existing |my |our )*(?:tests?|specs?|files?|functions?|modules?)|"
                 r"point me to|where (?:is|are|do|does|can)|which (?:file|test|spec|module|function|class)s?)")
    lookup = lookup and not (followup or review or inquiry or has(r"root cause|diagnose|investigate|why|how to|security issues?"))
    # A content lock limits a requested redesign. A prohibition on edits limits the whole task.
    scope_text, copy_limits = t, 0
    if ui and has(r"redesign|restyle|build|implement|create"):
        scope_text, copy_limits = re.subn(COPY_LIMIT, "", t)
    # A request to preserve the whole project overrides an apparent repair verb.
    no_touch = has(r"leave (?:the |this |my |all )?(?:files?|code|project|repo|repository|workspace|working tree|everything) (?:untouched|alone)|"
                   r"(?:without touching|(?:do not|don.t|never) touch) (?:the |any |my )?(?:files?|code|project|repo|repository|anything)|"
                   r"without (?:making )?(?:any )?(?:edits?|changes?)", scope_text)
    prohibited = re.search(r"\b(?:do not|don.t|never) (?:\w+ )?(?:"+CHANGE+r")\b", scope_text)
    readonly = bool(prohibited or no_touch or mode=="audit" or lookup or (inquiry and not followup) or has(
        r"read[ -]?only|change nothing|make no changes|no (?:code |file )?(?:edits?|changes?|writes?|implementation)|"
        r"(?:review|design|plan|analysis|explain|audit|investigate|investigation|lookup|explanation)[ -]only|"
        r"without (?:editing|changing|modifying)|leave .{0,32}unchanged|"
        r"how (?:can|do|should|would|could) (?:i|we)|explain (?:to me )?how to|(?:suggest|propose) (?:a |the )?fix", scope_text))
    repair = has(CHANGE+r"|polish|restyle|refresh|revamp|unslop|make|redesign")
    if review:
        repair = has(r"^(?:fix|implement|repair|resolve|patch)")
    repair = not readonly and (followup or repair)
    bug = has(r"race conditions?|debug\w*|crash\w*|root cause|diagnos\w*|investigat\w*|broken|flak\w*|wrong|regression|fails?|failing|bug|exception|error|incorrect|freezes?|double[ -]charg\w*|(?:repeated|duplicate) (?:payment|charge|debit|write|message|event|order|job)s?|twice|sometimes|intermittent\w*|doesn.t work|not working|404|500")
    bug = bug or has(r"oom|out of memory|does nothing|find the cause")
    if ui and not has(r"investigate|debug|crash\w*|fix|fail\w*|broken|regression|exception|incorrect|wrong|bug|not working|error when|diagnose"):
        # Error, 404 and 500 are also valid names for states the user wants to build.
        if has(r"(?:error|404|500)(?: and (?:empty|loading))? (?:states?|messages?|screens?|pages?|views?|banners?|boundaries|boundary)|(?:404|500) design"):
            bug=False
    if has(r"prevent|avoid|protect against") and not has(r"debug|fix|reproduce|investigate"):
        bug = False
    perf = has(r"slow\w*|latency|memory leak|profiling|profile (?:the |a )?(?:performance|runtime|latency|rendering|cpu|server|app|query|queries|build|code|memory)|speed up|benchmark\w*|perf(?:ormance)?|throughput|optim[izs]\w*|n\+1|jank|fps|lcp|inp|cls")
    perf = perf or has(r"make .{1,48} faster|(?:load|run|render|respond) faster")
    tiny = has(r"typos?|spelling|misspell\w*|punctuation|whitespace|wording|one.line copy|change (?:the )?(?:color|label|text)|adjust (?:the )?(?:padding|margin)|fix (?:the )?alignment")
    plan = has(r"plan|clarify|break (?:(?:it|this|that) )?down|decompose|requirements?|scope this")
    architecture_question = has(r"should (?:i|we) (?:split|merge|extract|separate|combine)") and has(r"monolith|services?|microservices?|modules?|packages?")
    architecture = architecture_question or has(r"architect\w*|system design|trade.offs?|design (?:an? |the )?(?:api|system|database|service|schema|distributed|backend)|compare (?:two )?(?:backend |api |system |database )*designs|module boundaries|adr")
    art = has(r"redesign|design|landing page|portfolio|brand|homepage|website|art direction|visual identity|design system|typography")
    ui_critique = has(r"ai slop|generic (?:ui|design)|unslop|critique|visual review|accessibility|a11y|contrast|polish|visual audit|what.s confusing")
    motion = has(r"animations?|animat\w*|transitions?|fade[ -]?(?:in|out)|parallax|cinematic|gsap|scroll scene|motion|frame rate|fps|reduced.motion")
    ship = has(r"release|deploy\w*|rollout|rollback|go.live|production.read\w*|ship|pre.commit|pull request|prepare (?:a |the )?pr|merge.ready|launch readiness")
    if ui and has(r"(?:deployment|release|deploy) (?:diagram|illustration|button|pipeline|screen|page|history|icon|view|badge)") and not has(r"deploy to|rollout|readiness|go.live"):
        ship=False
    compare_tools = bool(recipes or visual_tools) and has(r"compare|vs\.?|versus|which|should (?:i|we)|choose|recommend|evaluate|pick|trade.offs?")
    design_work = ui and has(r"polish|restyle|unslop|less (?:generic|ai)|look (?:premium|better)|make .* (?:premium|polished)|(?:improve|add|fix) (?:the )?(?:contrast|accessibility|a11y)")
    content_lock = copy_limits or has(r"(?:content|copy|text|wording) (?:must |should )?(?:remain|stay|unchanged|identical)|(?:preserve|keep|same|unchanged) (?:all |the |original |existing |website )*(?:content|copy|text|wording)|(?:do not|don.t) (?:rewrite|change) (?:the )?(?:content|copy|text)")
    all_pages = has(r"(?:all|every|each)(?: the| website| site| existing)* (?:pages?|routes?|screens?)|multi.page|site.wide|entire (?:site|website)")
    docs = has(r"readme|handoff|hand.off|changelog|documentation|write (?:the )?docs|document (?:the |this )?\w+")
    explicit_read = has(r"explain|teach|walk me through|why|how (?:does|can|do|should|would|could)|investigate|diagnose|what causes|what changed|trace|analyze|analyse|summari[zs]e")
    simple_answer = re.fullmatch(r"^(?:please )?(?:explain (?:what )?|(?:just )?tell me what |what does )(?:this |the )(?:function|helper|method|line|snippet)(?: (?:does|do|returns?|means?))?[?.!]*", t)
    local = has(r"rename (?:a |the |this )?local (?:variable|var|identifier)") or re.fullmatch(
        r"(?:please )?(?:bump (?:the )?version to v?\d+(?:\.\d+){1,2}|"
        r"rename (?:the )?variable \w+ to \w+ in [\w./-]+\.\w+)[.!]?", t)
    copy = has(r"one[ -]word (?:copy|text|label)|(?:change|fix|replace) (?:a |the )?(?:single |one )word")
    if not manual and mode in (None, "quick", "investigation"):
        if lookup:
            return direct_result("locate existing evidence", True, high, True, names)
        if simple_answer and not high:
            return direct_result("local explanation", True)
        if (local or copy) and not (followup or high or review or both or explicit_read or
                                    plan or architecture or motion or perf or ship or (bug and not copy)
                                    or has(r"across|public|exported|refactor|redesign|rewrite")) and not mode:
            return direct_result("isolated low-risk edit", readonly)
    # A resource supplies guidance, never write permission or a tool invocation.
    owners = list(dict.fromkeys(REFERENCES[key][1] for key in hints))
    if review and "ss-frontend" in owners and has(r"(?:build|implement|create) .+ (?:and|then) (?:review|critique|audit)"):
        if not readonly:
            repair = True
            review = False
    if hints and not repair:
        readonly = True
    reasons = []
    def choose(which, primary, reason):
        reasons.append(reason)
        return which, primary
    if manual:
        m, main = choose(next((k for k,v in MODE_DEFAULT.items() if v==manual), "standard"), manual, "explicit workflow")
    elif has(r"sharpen|rewrite (?:this |my )?prompt"):
        m, main = choose("investigation","sharpen","prompt refinement only")
    elif has(r"interrogate|adversarial review|challenge this|stress.test this design"):
        m, main = choose("audit","interrogate","evidence challenge")
    elif tiny and not (followup or high or review or bug or both or explicit_read or plan or
                       architecture or motion or perf or ship or has(r"implement|redesign|build|create")):
        m, main = choose("quick",None,"isolated low-risk edit")
    elif has(r"teach|help me understand"):
        m, main = choose("investigation","teach","learning request")
    elif has(r"why (?:did|was|were|is .+ designed|choose)|historical|rationale|decision history") and not bug:
        m, main = choose("investigation","why","historical evidence")
    elif (has(r"onboard\w*") and (not ui or has(r"onboard me|to (?:the |this )?(?:repo|repository|codebase)"))) or (
            not followup and has(PROJECT_MAP+r"|repo.?map|unfamiliar (?:project|repo(?:sitory)?)|where do i start")):
        m, main = choose("investigation","repo-map","project orientation")
    elif has(r"^(?:please )?write up") and not review:
        m, main = choose("standard","docs","technical writing")
    elif ship and not (bug or has(r"deploy button|release notes")):
        m, main = choose("readiness","delivery","release evidence")
    elif compare_tools and not review:
        m, main = choose("design","design-library","compare named UI choices")
        if not has(r"then (?:build|implement|apply|create)|and (?:build|implement|apply|create)"): readonly=True
    elif owners == ["ui-review"] and not (repair or both or explicit_read or plan or architecture or docs):
        m, main = choose("audit","ui-review","requested interaction or checklist")
    elif review or (ui and ui_critique and not art and not motion and not design_work and not repair):
        m, main = choose("audit","security-review" if sensitive else "ui-review" if ui and (ui_critique or not both) else "ss-review","review scope")
    elif owners and not (both or high or bug or architecture or plan or explicit_read or docs or perf):
        first = next((k for k in ("designer", "ss-frontend") if k in owners), owners[0])
        m, main = choose("standard" if first=="ss-frontend" else "design", first, "requested reference")
    elif design_work and not bug and not both and not plan and not explicit_read:
        m, main = choose("design","ss-frontend","improve a rendered screen")
    elif has(r"tdd|test.first|failing test"):
        m, main = choose("debugging","tdd","executable reproduction")
    elif perf and not motion:
        m, main = choose("debugging","performance","performance symptom or comparison")
    elif has(r"(?:write|add|create) (?:a |the |new )*(?:regression )?tests?") and not has(r"fix|repair|debug"):
        m, main = choose("standard","verification","test design")
    elif bug:
        m, main = choose("debugging","diagnose","isolate the failure")
    elif architecture:
        m, main = choose("architecture","architect","ownership and interface decisions")
    elif plan:
        m, main = choose("architecture","plan","decompose outcome")
    elif has(r"visuali[zs]e|diagram|chart|statechart") and not (ui and has(r"dashboard|website|homepage|page|screen|form")):
        m, main = choose("design","visualize","visual explanation")
    elif explicit_read and not repair:
        m, main = choose("investigation","how","read-only walkthrough")
    elif has(r"sprite.stacking|sprite stack|sprite turntable"):
        m, main = choose("design","sprite-stacking","layered artwork")
    elif has(r"(?:choose|compare|pick|select|recommend) .*(?:ui|component|animation|motion) (?:library|libraries)|design.library|choose a library"):
        m, main = choose("design","design-library","library choice")
    elif has(r"unslop|remove fluff|simplify prose") and not ui:
        m, main = choose("standard","unslop","prose editing")
    elif docs:
        m, main = choose("standard","docs","technical writing")
    elif has(r"refactor\w*|rename|restructure|dependenc\w*|upgrade|bump|replace package|deduplicate code|dead code|split .{1,60} into (?:\w+ )?modules"):
        m, main = choose("standard","maintenance","preserve behavior")
    elif has(r"tests?|coverage|verification strategy"):
        m, main = choose("standard","verification","test design")
    elif art and motion and not (both or be or data) and has(r"build|create|redesign|design (?:a |the )?(?:site|website|portfolio|landing page)"):
        m, main = choose("design","designer","start with the visitor and product")
    elif figma and not both:
        m, main = choose("design","ss-frontend","editable design deliverable")
    elif motion and not both:
        m, main = choose("design","animator","motion behavior")
    elif art and not (both or be or data):
        m, main = choose("design","designer","design direction")
    else:
        if not context and stack:
            # A cached map is only a tie-breaker for an otherwise ambiguous task.
            if callable(stack):
                stack = stack()
            context = {"Frontend":"ss-frontend","Backend":"backend-systems"}.get(stack)
        m, main = choose("standard",context, "affected layer" if context else "use project conventions")
    if mode and not manual:
        if mode=="quick" and (high or readonly or review or both or bug or architecture or explicit_read or ship or plan):
            reasons.append("quick override rejected for scope or risk")
        else:
            m = mode
            main = None if m=="quick" else MODE_DEFAULT.get(m,main)
            reasons.append("mode override")
    if m=="quick" and high:
        m,main="standard",context
    if sensitive: reasons.append("trust boundary")
    if data or pathrisk: reasons.append("persistent state or competing writers")
    if destructive: reasons.append("operational risk")
    if both: reasons.append("client and server")
    if manual in {"ui-review","security-review","ss-review"}: review=True
    readonly = (readonly or main in {"sharpen","how","why","teach","interrogate","security-review"} and not (main=="security-review" and repair)
                or (not repair and (review or m in ("audit","architecture","investigation","readiness") or explicit_read
                                    or main in {"design-library","plan","architect","ss-review","ui-review","diagnose"})))
    picks = []
    unavailable = []
    def add(key):
        if not key or key in picks or key in unavailable or len(picks)>=3: return
        if key in names: picks.append(key)
        else: unavailable.append(key)
    add(main)
    if m!="quick" and main not in {"sharpen","teach","why","how","repo-map","unslop","docs"}:
        if data or pathrisk:
            add("backend-systems")
            if both: add("ss-fullstack")
        if sensitive: add("security-review")
        if main=="designer":
            if (repair or has(r"redesign")) and not readonly: add("ss-frontend")
            if motion: add("animator")
        elif main=="animator":
            if art: add("designer")
            if perf: add("performance")
        elif main=="sprite-stacking": add("animator")
        elif main not in ("design-library","visualize","ui-review") and context and (main!="verification" or both):
            add(context)
        if main=="diagnose" and repair and not readonly: add("tdd")
        if main and main not in ("ss-fullstack","ss-frontend","backend-systems") and not picks and not readonly: add("verification")
        if main=="ss-fullstack" and art: add("designer")
        if high and not picks: add("ss-review")
    if manual:
        picks = requested.copy()
        if (both and (data or pathrisk)) or (money and main in {"designer","ss-frontend","animator","ui-review","design-library"}):
            # Preserve the named lead and reserve space for the service and contract.
            picks = picks[:1]
            add("backend-systems")
            if both: add("ss-fullstack")
            for key in requested:
                add(key)
        # A critique of requested implementation is a final step, unless explicitly read-only.
        if "ss-frontend" in picks and len(picks)>1 and not readonly:
            stages = ["designer","ss-frontend","animator","ui-review"]
            picks = sorted(picks,key=lambda k: stages.index(k) if k in stages else 2)
        if "ss-frontend" in picks and (figma or art) and not mode:
            m="design"
        unavailable = []
    elif design_work and main=="ss-frontend":
        add("ui-review")
    elif main=="ss-frontend" and "hairline" in recipes:
        add("animator")
    if readonly and review and "image-to-code" in hints:
        add("ss-frontend")
    if owners and m!="quick" and (main in owners or manual) and not (both or high):
        for owner in owners:
            add(owner)
        if not readonly:
            picks.sort(key=lambda k: -1 if k=="designer" else 1 if k=="ui-review" else 0)
    if len(picks)>3:
        reasons.append("defer remaining workflows")
        picks = picks[:2]+["ui-review"] if picks[-1]=="ui-review" else picks[:3]
    if not repair and set(picks) & {"ss-review","ui-review","security-review"}:
        readonly=True
    if "interrogate" in picks or "sharpen" in picks:
        readonly=True
    guides = []
    if m!="quick" and "ss-frontend" in names and (ui or manual=="ss-frontend"):
        guides = [*recipes]
        if figma: guides.append("figma")
        if all_pages or content_lock: guides.append("preserve")
    if m=="quick" or not set(names).intersection({"design-library","ss-frontend"}): visual_tools=[]

    for key in hints:
        label, owner, _ = REFERENCES[key]
        if owner in picks:
            guides.append(key)
            visual_tools.append(label)

    checks = ["Read only. Cite evidence and gaps."] if readonly else ["Review the real diff and verify the affected behavior."]
    if figma and not readonly:
        checks[0]="Verify the requested Figma deliverable. Edit application files only when requested."
    if high:
        checks.append("Check the invariant, denied or duplicate paths, rollback and blast radius.")
    if money:
        checks.append("Trace all writers by durable operation ID, distinct from delivery ID. "
                      "Check replay, competing writes, committed effects and recovery after failure.")
    if both: checks.append("Compare success and error payloads on client and server.")
    if (ui or m=="design") and m!="quick" and main!="verification": checks.append("Check rendered states, keyboard and narrow widths.")
    if motion: checks.append("Check motion budget and the reduced-motion alternative.")
    if m!="quick" and ui:
        if all_pages: checks.append("Inventory each source route. Compare content, links, assets and interactions on every destination frame or page.")
        if content_lock: checks.append("Preserve exact copy, labels, claims and links. Compare against source.")
        if figma and readonly: checks.append("Inspect existing Figma evidence. Do not edit the file.")
        if figma and not readonly: checks.append("Check Figma write access and output scope. Verify editable frames and return real links or state the blocker.")
        if design_work or art: checks.append("Compare the first viewport and one real action before and after.")
    if "playwright-cli" in guides: checks.append("Check Escape and focus return on a safe fixture.")
    if "image-to-code" in guides: checks.append("Compare the supplied reference and render at matching dimensions.")
    if unavailable: reasons.append("not installed: "+", ".join(unavailable))
    return dict(mode=m,risk="high" if high else "low" if m=="quick" else "normal",
                read_only=bool(readonly),skills=picks,reasons=reasons,checks=checks,guides=guides,resources=visual_tools)
