from stats import get_puuid,matches_summary,win_rate,avg_kda,champ_counts

from flask import Flask,request,render_template
app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/result")
def result():
    name = request.args.get("name")
    tag = request.args.get("tag")

    puuid = get_puuid(name,tag)
    if not puuid:
        return render_template("result.html", error="サモナーが見つかりません")
    
    matches = matches_summary(puuid)
    if not matches:
        return "試合データが取得できません"
    match_results = []
    
    for m in matches:
        if m["win"] == True:
            match_results.append(1)
        else:
            match_results.append(0)

    winrate = win_rate(match_results)
    total_wins = sum(match_results)
    avgkda = avg_kda(matches)
    mostplayed,_ = champ_counts(matches)

    return render_template("result.html",name=name,tag=tag,winrate=round(winrate,1),
                           total_wins=total_wins,matches=matches,avgkda=round(avgkda,2),mostplayed=mostplayed)


if __name__=="__main__":
    app.run(debug=True)