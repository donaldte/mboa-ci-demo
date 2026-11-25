#!/usr/bin/env bash
# Le ménage des branches, appelé chaque nuit par .github/workflows/nettoyage.yml.
#
# Supprime une branche seulement si tout son travail est déjà dans la branche principale :
#   - sa pull request a été fusionnée (squash comprise), et personne n'a poussé dessus depuis ;
#   - ou elle n'a aucun commit qui manque à la branche principale.
# Garde les autres : protégée, une PR ouverte dessus, ou du travail pas encore fusionné
# (signalé quand il n'a pas bougé depuis $JOURS jours : à regarder par un humain).
#
# SIMULATION=true (par défaut) : montre ce qui serait supprimé, sans rien supprimer.
# Il faut GH_TOKEN (contents: write, pull-requests: read) et GITHUB_REPOSITORY (owner/dépôt).
set -euo pipefail

depot=${GITHUB_REPOSITORY:?"GITHUB_REPOSITORY manque (owner/dépôt)"}
simulation=${SIMULATION:-true}
jours=${JOURS:-30}
resume=${GITHUB_STEP_SUMMARY:-/dev/null}

principale=$(gh api "repos/$depot" --jq .default_branch)
limite=$(date -u -d "$jours days ago" +%s)

# Les PR fusionnées venues de ce dépôt : leur branche, et le dernier commit qui a été fusionné.
declare -A fusionnee=()
while IFS=$'\t' read -r branche sha numero; do
	[ -n "$branche" ] && fusionnee[$branche]="$sha $numero"
done < <(gh pr list --repo "$depot" --state merged --limit 200 \
	--json headRefName,headRefOid,number,isCrossRepository \
	--jq '.[] | select(.isCrossRepository | not) | [.headRefName, .headRefOid, (.number | tostring)] | @tsv')

titre="### 🧹 Ménage des branches"
[ "$simulation" = true ] && titre="$titre (simulation : rien n'est supprimé)"
printf '%s\n\n| Branche | Décision | Pourquoi |\n|---|---|---|\n' "$titre" >> "$resume"
note() { # note <branche> <décision> <pourquoi>
	printf '| `%s` | %s | %s |\n' "$1" "$2" "$3" >> "$resume"
	printf '%-28s %-14s %s\n' "$1" "$2" "$3"
}
ouvertes() { gh pr list --repo "$depot" --state open "$@" --json number --jq length; }

compte=0
while IFS=$'\t' read -r branche sha protegee; do
	[ "$branche" = "$principale" ] && continue
	if [ "$protegee" = true ]; then
		note "$branche" gardée "protégée"
		continue
	fi
	if [ "$(ouvertes --head "$branche")" != 0 ]; then
		note "$branche" gardée "une PR ouverte"
		continue
	fi
	if [ "$(ouvertes --base "$branche")" != 0 ]; then
		note "$branche" gardée "la base d'une PR ouverte"
		continue
	fi

	raison=""
	if [ -n "${fusionnee[$branche]:-}" ] && [ "${fusionnee[$branche]%% *}" = "$sha" ]; then
		raison="PR #${fusionnee[$branche]##* } fusionnée"
	elif [ "$(gh api "repos/$depot/compare/$principale...$sha" --jq .ahead_by)" = 0 ]; then
		raison="rien qui manque à $principale"
	fi

	if [ -n "$raison" ]; then
		if [ "$simulation" = true ]; then
			note "$branche" "à supprimer" "$raison"
			compte=$((compte + 1))
		elif gh api --method DELETE "repos/$depot/git/refs/heads/$branche" > /dev/null; then
			note "$branche" supprimée "$raison"
			compte=$((compte + 1))
		else
			note "$branche" gardée "suppression refusée (une règle la protège ?)"
		fi
		continue
	fi

	quand=$(gh api "repos/$depot/commits/$sha" --jq .commit.committer.date)
	if [ "$(date -u -d "$quand" +%s)" -lt "$limite" ]; then
		note "$branche" "gardée ⚠️" "pas fusionnée, rien depuis le ${quand%%T*} : à regarder"
	else
		note "$branche" gardée "du travail en cours"
	fi
done < <(gh api --paginate "repos/$depot/branches" --jq '.[] | [.name, .commit.sha, (.protected | tostring)] | @tsv')

if [ "$simulation" = true ]; then
	echo "$compte branche(s) à supprimer. Pour de vrai : Run workflow, simulation décochée (ou cette nuit)."
else
	echo "$compte branche(s) supprimée(s)."
fi
