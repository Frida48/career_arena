"""Git: əmrlər ardıcıllığı təmiz qovluqda real git ilə icra olunur, sualın cavabı son əmrin çıxışıdır.
(İstifadəçi adı və tarix sabitdir; commit heşləri soruşulmur.)"""
from skcore import Bad, mcqs

L = "bash"
FILES = ["a.txt", "b.txt", "app.py", "index.html", "README.md", "main.go", "notes.txt"]
ASK = "Əmrlər ardıcıl icra olunduqda son əmr ekrana nə çıxaracaq?"


def out(code, muts=(), extra=(), why="", ask=ASK):
    return dict(kind="out", lang=L, code=code.strip("\n"), muts=[m.strip("\n") for m in muts], extra=list(extra), why=why, ask=ask)


def fill(code, cands, why="", ask=None):
    d = dict(kind="fill", lang=L, code=code.strip("\n"), cands=list(cands), why=why)
    if ask:
        d["ask"] = ask
    return d


def commits(r, n, files=None, start=1):
    files = files or r.sample(FILES, 2)
    lines = []
    for i in range(n):
        f = files[i % len(files)]
        lines.append(f'echo "v{start + i}" >> {f}')
        lines.append(f"git add {f}")
        lines.append(f'git commit -q -m "dəyişiklik {start + i}"')
    return lines


# ======================= BAŞLANĞIC =======================
def b_count(r):
    n = r.randint(2, 5)
    code = "\n".join(["git init -q"] + commits(r, n) + ["git log --oneline | wc -l"])
    return out(code, why="Hər git commit bir commit yaradır; git log --oneline hər commit üçün bir sətir verir.")


def b_untracked(r):
    fs = r.sample(FILES, 4)
    k = r.randint(1, 3)
    lines = ["git init -q"] + [f"echo x > {f}" for f in fs] + [f"git add {f}" for f in fs[:k]] + ["git status --porcelain | grep -c '^??'"]
    return out("\n".join(lines), why="«??» izlənməyən (untracked) faylları göstərir; git add edilən fayllar artıq mərhələdədir (staged).")


def b_branch(r):
    b1, b2 = r.sample(["feature", "dev", "fix-login", "test", "design"], 2)
    k = r.randint(0, 2)
    lines = ["git init -q"] + commits(r, 1) + [f"git branch {b1}", f"git checkout -q -b {b2}"]
    if k == 1:
        lines.append(f"git checkout -q {b1}")
    elif k == 2:
        lines.append("git checkout -q main")
    lines.append("git branch --show-current")
    return out("\n".join(lines), extra=["main", b1, b2, "master", "HEAD"], why="git branch yalnız budaq yaradır, keçid etmir; git checkout -b həm yaradır, həm keçir.")


def b_branch_count(r):
    names = r.sample(["feature", "dev", "fix", "test", "design", "api"], r.randint(2, 4))
    lines = ["git init -q"] + commits(r, 1) + [f"git branch {n}" for n in names]
    if r.random() < 0.5:
        lines.append(f"git branch -d {names[0]}")
    lines.append("git branch | wc -l")
    return out("\n".join(lines), why="git branch -d budağı silir; siyahıda main də sayılır.")


def b_modified(r):
    f1, f2, f3 = r.sample(FILES, 3)
    lines = ["git init -q", f"echo 1 > {f1}", f"echo 1 > {f2}", f"git add {f1} {f2}", 'git commit -q -m "ilk"', f"echo 2 >> {f1}", f"echo 1 > {f3}"]
    k = r.randint(0, 2)
    lines.append(["git status --porcelain | wc -l", "git diff --name-only", "git status --porcelain | grep -c '^ M'"][k])
    return out("\n".join(lines))


def b_restore(r):
    f = r.choice(FILES)
    lines = ["git init -q", f'echo "bir" > {f}', f"git add {f}", 'git commit -q -m "1"', f'echo "iki" > {f}', f"git add {f}", 'git commit -q -m "2"',
             f'echo "üç" > {f}']
    k = r.randint(0, 2)
    lines += [[f"git checkout -- {f}", f"cat {f}"], [f"git checkout HEAD~1 -- {f}", f"cat {f}"], [f"git show HEAD~1:{f}"]][k]
    return out("\n".join(lines), extra=["bir", "iki", "üç"], why="git checkout -- fayl son commit-dəki versiyanı qaytarır; HEAD~1 bir əvvəlki commit-dir.")


def bf_cmd(r):
    n = r.randint(2, 4)
    lines = ["git init -q"] + commits(r, n) + ["git ___", "git log --oneline | wc -l"]
    return fill("\n".join(lines), ["log -1 --oneline > /dev/null", "reset -q --hard HEAD~1", "commit -q --allow-empty -m boş", "branch yeni", "stash -q"],
                ask="Son əmrin çıxışı «{out}» olması üçün ___ yerinə hansı git əmri yazılmalıdır?")


# ======================= ORTA =======================
def m_merge(r):
    n1, n2 = r.randint(1, 3), r.randint(1, 3)
    ff = r.random() < 0.5
    lines = ["git init -q"] + commits(r, 1, ["a.txt"]) + ["git checkout -q -b feature"] + commits(r, n1, ["f.txt"], 10)
    lines += ["git checkout -q main"]
    if not ff:
        lines += commits(r, n2, ["m.txt"], 20)
    lines += ["git merge -q --no-edit feature", "git log --oneline | wc -l"]
    return out("\n".join(lines), why="Əgər main dəyişməyibsə, birləşmə fast-forward olur (yeni commit yaranmır); əks halda merge commit əlavə olunur.")


def m_merge_noff(r):
    n1 = r.randint(1, 3)
    noff = r.random() < 0.5
    lines = ["git init -q"] + commits(r, 1, ["a.txt"]) + ["git checkout -q -b feature"] + commits(r, n1, ["f.txt"], 10) + ["git checkout -q main"]
    lines += [f"git merge -q {'--no-ff ' if noff else ''}--no-edit feature", "git log --oneline --merges | wc -l"]
    return out("\n".join(lines), why="--no-ff fast-forward mümkün olsa belə merge commit yaradır.")


def m_reset(r):
    n = r.randint(3, 5)
    mode = r.choice(["--soft", "--mixed", "--hard"])
    k = r.randint(1, 2)
    lines = ["git init -q"] + commits(r, n, ["a.txt", "b.txt"]) + [f"git reset -q {mode} HEAD~{k}"]
    q = r.randint(0, 1)
    lines.append(["git log --oneline | wc -l", "git status --porcelain | wc -l"][q])
    muts = ["\n".join(lines).replace(f"reset -q {mode}", f"reset -q {m}") for m in ["--soft", "--mixed", "--hard"] if m != mode]
    return out("\n".join(lines), muts, why="--soft dəyişiklikləri mərhələdə saxlayır, --mixed işçi qovluqda saxlayır, --hard isə tamamilə silir.")


def m_revert(r):
    f = r.choice(FILES)
    lines = ["git init -q", f'echo "A" > {f}', f"git add {f}", 'git commit -q -m "1"', f'echo "B" > {f}', f"git commit -q -am \"2\"",
             f'echo "C" > {f}', 'git commit -q -am "3"', "git revert --no-edit HEAD > /dev/null"]
    k = r.randint(0, 1)
    lines.append([f"cat {f}", "git log --oneline | wc -l"][k])
    return out("\n".join(lines), extra=["A", "B", "C", "2", "3", "4"], why="git revert commit-i silmir, onun dəyişikliyini ləğv edən yeni commit yaradır.")


def m_stash(r):
    f = r.choice(FILES)
    lines = ["git init -q", f'echo "1" > {f}', f"git add {f}", 'git commit -q -m "ilk"', f'echo "2" >> {f}', "git stash -q"]
    k = r.randint(0, 2)
    lines += [[f"wc -l < {f}"], ["git stash pop -q", f"wc -l < {f}"], ["git stash list | wc -l"]][k]
    return out("\n".join(lines), why="git stash yaddaşa alınmamış dəyişiklikləri kənara qoyur və işçi qovluğu son commit vəziyyətinə qaytarır.")


def m_tags(r):
    n = r.randint(3, 5)
    lines = ["git init -q"]
    tags = 0
    for i in range(n):
        lines += commits(r, 1, ["a.txt"], i + 1)
        if r.random() < 0.6:
            lines.append(f"git tag v1.{i}")
            tags += 1
    if tags == 0:
        raise Bad
    lines.append("git tag | wc -l")
    return out("\n".join(lines))


def m_gitignore(r):
    fs = ["app.log", "error.log", "main.py", "notes.txt", "build/out.bin", "config.env"]
    pat = r.choice(["*.log", "build/", "*.env\n*.log", "notes.txt"])
    lines = ["git init -q", "mkdir -p build"] + [f"echo x > {f}" for f in fs] + [f"printf '{pat.replace(chr(10), chr(92) + 'n')}\\n' > .gitignore",
                                                                              "git status --porcelain --untracked-files=all | wc -l"]
    return out("\n".join(lines), why=".gitignore-a uyğun gələn fayllar izlənməyənlər siyahısında görünmür; .gitignore faylının özü isə görünür.")


def m_amend(r):
    n = r.randint(2, 4)
    lines = ["git init -q"] + commits(r, n, ["a.txt"]) + ['echo "son" >> a.txt', "git add a.txt", 'git commit -q --amend -m "yeni ad"']
    k = r.randint(0, 1)
    lines.append(["git log --oneline | wc -l", "git log -1 --format=%s"][k])
    return out("\n".join(lines), why="--amend son commit-i əvəz edir (yeni commit əlavə etmir).")


def mf_reset(r):
    n = r.randint(3, 5)
    lines = ["git init -q"] + commits(r, n, ["a.txt", "b.txt"]) + ["git reset -q ___ HEAD~1", "git status --porcelain | wc -l"]
    return fill("\n".join(lines), ["--hard", "--soft", "--mixed", "--keep", "--merge"],
                ask="Son əmrin çıxışı «{out}» olması üçün ___ yerinə hansı rejim yazılmalıdır?")


def mo_numstat(r):
    f = r.choice(FILES)
    n = r.randint(3, 6)
    keep = sorted(r.sample(range(1, n + 1), r.randint(1, n - 1)))
    add = r.randint(1, 4)
    lines = ["git init -q", f"seq 1 {n} > {f}", f"git add {f}", 'git commit -q -m "ilk"',
             f"seq 1 {n} | grep -x -E '{'|'.join(map(str, keep))}' > tmp && mv tmp {f}", f"seq 101 {100 + add} >> {f}",
             f"git diff --numstat | cut -f1,2 | tr '\\t' ' '"]
    return out("\n".join(lines), why="git diff --numstat hər fayl üçün əlavə olunan və silinən sətirlərin sayını göstərir.")


def mo_lsfiles(r):
    fs = r.sample(FILES, r.randint(3, 5))
    k = r.randint(1, len(fs) - 1)
    lines = ["git init -q"] + [f"echo x > {f}" for f in fs] + ["git add .", 'git commit -q -m "ilk"'] + [f"git rm -q --cached {f}" for f in fs[:k]]
    if r.random() < 0.5:
        lines.append(f"git rm -q {fs[-1]}")
    lines.append(r.choice(["git ls-files | wc -l", "ls | wc -l"]))
    return out("\n".join(lines), why="git rm --cached faylı izləmədən çıxarır, amma diskdə saxlayır; git rm isə həm izləmədən, həm diskdən silir.")


# ======================= İRƏLİ =======================
def a_conflict(r):
    f = r.choice(FILES)
    same = r.random() < 0.5
    lines = ["git init -q", f'echo "baza" > {f}', f"git add {f}", 'git commit -q -m "1"', "git checkout -q -b feature",
             f'echo "feature" > {f}', 'git commit -q -am "f"', "git checkout -q main"]
    if same:
        lines += [f'echo "main" > {f}', 'git commit -q -am "m"']
    else:
        lines += ['echo "yeni" > other.txt', "git add other.txt", 'git commit -q -m "m"']
    lines += ["git merge -q --no-edit feature > /dev/null 2>&1 && echo uğurlu || echo konflikt"]
    return out("\n".join(lines), extra=["uğurlu", "konflikt"] + ["xəta", "fast-forward", "boş"], why="Eyni faylın eyni sətri iki budaqda fərqli dəyişdirilibsə, birləşmədə konflikt yaranır.")


def a_rebase(r):
    n1, n2 = r.randint(1, 3), r.randint(1, 3)
    lines = ["git init -q"] + commits(r, 1, ["a.txt"]) + ["git checkout -q -b feature"] + commits(r, n1, ["f.txt"], 10)
    lines += ["git checkout -q main"] + commits(r, n2, ["m.txt"], 20) + ["git checkout -q feature", "git rebase -q main"]
    k = r.randint(0, 1)
    lines.append(["git log --oneline | wc -l", "git log --oneline --merges | wc -l"][k])
    return out("\n".join(lines), why="Rebase feature commit-lərini main-in üzərinə köçürür: tarix xətti olur, merge commit yaranmır.")


def a_cherry(r):
    lines = ["git init -q", 'echo "0" > x.txt', "git add x.txt", 'git commit -q -m "baza"', "git checkout -q -b dev",
             'echo "1" > a.txt', "git add a.txt", 'git commit -q -m "A"', 'echo "2" > b.txt', "git add b.txt", 'git commit -q -m "B"',
             'echo "3" > c.txt', "git add c.txt", 'git commit -q -m "C"', "git checkout -q main"]
    pick = r.choice(["dev~1", "dev", "dev~2"])
    lines += [f"git cherry-pick {pick} > /dev/null", "ls | tr '\\n' ' '"]
    return out("\n".join(lines), why="cherry-pick yalnız seçilmiş commit-in dəyişikliyini cari budağa köçürür.")


def a_revlist(r):
    n1, n2 = r.randint(1, 4), r.randint(1, 4)
    lines = ["git init -q"] + commits(r, 2, ["a.txt"]) + ["git checkout -q -b feature"] + commits(r, n1, ["f.txt"], 10)
    lines += ["git checkout -q main"] + commits(r, n2, ["m.txt"], 20)
    k = r.randint(0, 1)
    lines.append(["git rev-list --count main..feature", "git rev-list --count feature..main"][k])
    return out("\n".join(lines), why="A..B — B-də olub A-da olmayan commit-lər.")


def a_reflog(r):
    n = r.randint(3, 5)
    k = r.randint(1, 2)
    lines = ["git init -q"] + commits(r, n, ["a.txt"]) + [f"git reset -q --hard HEAD~{k}", "git reset -q --hard 'HEAD@{1}'", "git log --oneline | wc -l"]
    return out("\n".join(lines), why="HEAD@{1} HEAD-in reflog-dakı əvvəlki mövqeyidir; --hard reset-dən sonra itmiş commit-ləri bərpa etməyə imkan verir.")


def a_detached(r):
    n = r.randint(3, 4)
    lines = ["git init -q"] + commits(r, n, ["a.txt"]) + ["git checkout -q HEAD~1", "git branch --show-current | wc -c"]
    return out("\n".join(lines), extra=["0", "1", "5", "main"], why="Commit-ə birbaşa keçəndə HEAD ayrılmış (detached) vəziyyətə düşür — cari budaq yoxdur, çıxış boşdur.")


def a_squash(r):
    n1 = r.randint(2, 4)
    lines = ["git init -q"] + commits(r, 1, ["a.txt"]) + ["git checkout -q -b feature"] + commits(r, n1, ["f.txt"], 10)
    lines += ["git checkout -q main", "git merge -q --squash feature > /dev/null", 'git commit -q -m "squash"', "git log --oneline | wc -l"]
    return out("\n".join(lines), why="--squash bütün dəyişiklikləri bir commit kimi birləşdirir.")


def af_cmd(r):
    lines = ["git init -q", 'echo "1" > a.txt', "git add a.txt", 'git commit -q -m "1"', 'echo "2" > a.txt', 'git commit -q -am "2"', 'echo "3" > a.txt', 'git commit -q -am "3"',
             "git ___ > /dev/null 2>&1", "cat a.txt; git log --oneline | wc -l"]
    return fill("\n".join(lines).replace("cat a.txt; git log --oneline | wc -l", "echo $(cat a.txt) $(git log --oneline | wc -l)"),
                ["revert --no-edit HEAD", "reset --hard HEAD~1", "reset --soft HEAD~1", "checkout HEAD~1 -- a.txt", "commit --allow-empty -m x"],
                ask="Son əmrin çıxışı «{out}» olması üçün ___ yerinə hansı əmr yazılmalıdır?")


BEGIN_C = [("cnt", b_count), ("untr", b_untracked), ("br", b_branch), ("brc", b_branch_count), ("mod", b_modified), ("rest", b_restore), ("fcmd", bf_cmd)]
BEGIN_O = [("cnt", b_count), ("untr", b_untracked), ("brc", b_branch_count), ("mod", b_modified), ("br", b_branch)]
MID_C = [("merge", m_merge), ("noff", m_merge_noff), ("reset", m_reset), ("revert", m_revert), ("stash", m_stash), ("tags", m_tags), ("ign", m_gitignore),
         ("amend", m_amend), ("freset", mf_reset)]
MID_O = [("merge", m_merge), ("reset", m_reset), ("stash", m_stash), ("tags", m_tags), ("ign", m_gitignore), ("amend", m_amend), ("num", mo_numstat), ("ls", mo_lsfiles)]
ADV_C = [("conf", a_conflict), ("rebase", a_rebase), ("cherry", a_cherry), ("rev", a_revlist), ("reflog", a_reflog), ("det", a_detached), ("squash", a_squash), ("fcmd", af_cmd)]
ADV_O = [("num", mo_numstat), ("ls", mo_lsfiles), ("rebase", a_rebase), ("cherry", a_cherry), ("rev", a_revlist), ("reflog", a_reflog), ("squash", a_squash), ("merge", m_merge), ("reset", m_reset)]

K_BEGIN = mcqs([
    ("Yeni Git repozitoriyası yaradan əmr hansıdır?", "git init", ["git start", "git new", "git create", "git repo"]),
    ("Faylı növbəti commit üçün mərhələyə (staging) əlavə edən əmr hansıdır?", "git add", ["git commit", "git stage-file", "git push", "git save"]),
    ("Uzaq repozitoriyanı yerli kompüterə köçürən əmr hansıdır?", "git clone", ["git pull", "git copy", "git fetch-all", "git download"]),
    ("Yerli commit-ləri uzaq repozitoriyaya göndərən əmr hansıdır?", "git push", ["git pull", "git send", "git upload", "git commit"]),
    ("Uzaq repozitoriyadan dəyişiklikləri yükləyib cari budaqla birləşdirən əmr hansıdır?", "git pull", ["git push", "git fetch", "git clone", "git merge-remote"]),
    ("İşçi qovluğun vəziyyətini göstərən əmr hansıdır?", "git status", ["git state", "git info", "git log", "git show-all"]),
    ("Commit tarixçəsini göstərən əmr hansıdır?", "git log", ["git history", "git status", "git commits", "git list"]),
    ("Git-in izləməməli olduğu faylların siyahısı hansı faylda yazılır?", ".gitignore", [".gitconfig", ".gitkeep", "ignore.txt", ".git/exclude-list"]),
    ("Yeni budaq yaradıb ona keçən əmr hansıdır?", "git checkout -b ad", ["git branch -c ad", "git new ad", "git switch ad (budaq yoxdursa)", "git branch --go ad"]),
    ("Commit-in mesajı hansı parametrlə verilir?", "-m", ["-t", "--text", "-c", "-msg"]),
])
K_MID = mcqs([
    ("git fetch ilə git pull arasındakı fərq nədir?", "fetch yalnız yükləyir, pull isə yükləyib cari budaqla birləşdirir", ["fərq yoxdur", "pull yalnız yükləyir", "fetch dəyişiklikləri göndərir", "fetch commit-ləri silir"]),
    ("git reset --hard nə edir?", "HEAD-i, mərhələni və işçi qovluğu göstərilən commit-ə qaytarır (yaddaşa alınmamış dəyişikliklər itir)", ["yalnız HEAD-i dəyişir", "yalnız mərhələni təmizləyir", "yeni commit yaradır", "uzaq repozitoriyanı silir"]),
    ("git revert ilə git reset arasındakı əsas fərq nədir?", "revert ləğvetmə üçün yeni commit yaradır, reset isə tarixçəni geri çəkir", ["fərq yoxdur", "reset yeni commit yaradır", "revert tarixçəni silir", "revert yalnız faylları silir"]),
    ("Fast-forward merge nə vaxt mümkündür?", "hədəf budaqda birləşdirilən budaqdan sonra yeni commit olmadıqda", ["həmişə", "konflikt olduqda", "budaqlar fərqli repozitoriyada olduqda", "heç vaxt"]),
    ("git stash nə edir?", "yaddaşa alınmamış dəyişiklikləri müvəqqəti kənara qoyur", ["commit-ləri silir", "budağı silir", "dəyişiklikləri uzaq repozitoriyaya göndərir", "faylları .gitignore-a əlavə edir"]),
    ("Uzaq repozitoriyanın standart adı nədir?", "origin", ["main", "remote", "master", "upstream həmişə"]),
    ("git tag nə üçün istifadə olunur?", "müəyyən commit-i (məs. versiyanı) adla işarələmək üçün", ["budaq yaratmaq üçün", "faylı silmək üçün", "konflikti həll etmək üçün", "commit mesajını dəyişmək üçün"]),
    ("git commit --amend nə edir?", "son commit-i (mesajını və/və ya məzmununu) dəyişdirir", ["yeni budaq yaradır", "bütün commit-ləri birləşdirir", "uzaq repozitoriyanı yeniləyir", "son commit-i silib heç nə yaratmır"]),
])
K_ADV = mcqs([
    ("Paylaşılan (push olunmuş) budaqda rebase etmək niyə təhlükəlidir?", "tarixçəni yenidən yazır və digər istifadəçilərin işi ilə ziddiyyət yaradır", ["fayllar silinir", "repozitoriya bağlanır", "commit mesajları itir", "heç bir təhlükəsi yoxdur"]),
    ("git bisect nə üçün istifadə olunur?", "ikili axtarışla xətanı yaradan commit-i tapmaq üçün", ["budaqları birləşdirmək üçün", "faylları müqayisə etmək üçün", "commit-ləri sıxmaq üçün", "uzaq repozitoriyanı yoxlamaq üçün"]),
    ("git reflog nəyi göstərir?", "HEAD-in və budaqların yerli hərəkət tarixçəsini", ["uzaq repozitoriyanın loqunu", "yalnız merge commit-ləri", "silinmiş faylların siyahısını", "konfiqurasiya dəyişikliklərini"]),
    ("git push --force-with-lease adi --force-dan nə ilə fərqlənir?", "uzaq budaq gözlənilən vəziyyətdə deyilsə (başqası push edibsə) göndərməni rədd edir", ["fərq yoxdur", "daha sürətlidir", "yalnız tag-ləri göndərir", "konfliktləri avtomatik həll edir"]),
    ("Interaktiv rebase (git rebase -i) ilə nə etmək olar?", "commit-ləri birləşdirmək, sırasını dəyişmək, mesajlarını redaktə etmək", ["yalnız budaq yaratmaq", "uzaq repozitoriyanı klonlamaq", "faylları şifrələmək", "tag-ləri silmək"]),
    ("Git Flow modelində hansı budaqlar əsas sayılır?", "main (master) və develop", ["yalnız main", "feature və hotfix", "release və tag", "origin və upstream"]),
    ("git submodule nədir?", "bir repozitoriyanın içində başqa repozitoriyanı müəyyən commit-də daxil etmək mexanizmi", ["budağın alt budağı", "faylın köhnə versiyası", "tag-in növü", "commit-in bir hissəsi"]),
    ("Detached HEAD vəziyyətində yaradılan commit-lər nə vaxt itə bilər?", "başqa budağa keçdikdən sonra onlara budaq və ya tag işarə etmirsə", ["heç vaxt", "dərhal", "push edildikdə", "git status çağırılanda"]),
])
BEGIN_C += K_BEGIN
MID_C += K_MID
ADV_C += K_ADV
LEVELS = {"beginner": (BEGIN_C, BEGIN_O), "intermediate": (MID_C, MID_O), "advanced": (ADV_C, ADV_O)}
