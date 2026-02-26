import os
import requests

API_KEY = os.environ.get("RIOT_API_KEY")

if not API_KEY:
  raise ValueError("RIOT_API_KEYが環境変数に設定されていません。")

headers = {"X-Riot-Token": API_KEY}

def get_latest_version():
    url = "https://ddragon.leagueoflegends.com/api/versions.json"
    res = requests.get(url)
    return res.json()[0]

def get_puuid(game_name,tag_line):
  url = f"https://asia.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
  res = requests.get(url,headers=headers)

  if res.status_code !=200:
    return None
  data = res.json()
  return data.get("puuid")

def matches_summary(puuid,count=20):
  url = f"https://asia.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?start=0&count={count}"
  res = requests.get(url,headers=headers)
  match_ids = res.json()

  results = []
  
  version = get_latest_version()
  for match_id in match_ids:
    url = f"https://asia.api.riotgames.com/lol/match/v5/matches/{match_id}"
    res = requests.get(url,headers=headers)
    match_data = res.json()

    participants = match_data["info"]["participants"]
    mydata = None

    
    for p in participants:
      if p["puuid"] == puuid:
        mydata = p
        break

    if mydata:
      results.append({
          "win":mydata["win"],"kills":mydata['kills'],"deaths":mydata['deaths'],"assists":mydata['assists'],
          "champion": mydata["championName"],
          "champion_img":f"https://ddragon.leagueoflegends.com/cdn/{version}/img/champion/{mydata['championName']}.png"
          })

  return results

def win_rate(wins):
  valid = [w for w in wins if w != -1]
  total = len(valid)

  if total == 0:
    return 0
  win = sum(valid)
  rate = win / total * 100
  return rate

def avg_kda(matches):
  total_kills = 0
  for m in matches:
      total_kills += m["kills"]
  total_deaths =0
  for m in matches:
      total_deaths += m["deaths"] 
  total_assists =0
  for m in matches:
    total_assists += m["assists"]
    
  if total_deaths == 0:
    return "Perfect"
  else:
    return round((total_kills + total_assists) / total_deaths,2)
  
def champ_counts(matches):
  champ_count = {}
  for m in matches:
    champ = m["champion"]
    if champ not in champ_count:
      champ_count[champ] = 1
    else:
      champ_count[champ] += 1
  
  if not champ_count:
    return None,0
  
  most_played = max(champ_count,key=champ_count.get)
  return most_played,champ_count[most_played]

