#!/bin/bash
# The state of the releases in flight: the branch release-state of this repository (one directory
# per release key: request.json, <builder>.json per report, result.json), as a worktree of the
# workflow's checkout (it uses that checkout's credentials). Every writer writes only its own
# files, so concurrent pushes are rebased without conflicts. releases/README.md.
#
#   tools/release-state.sh checkout DIR          the branch in DIR (an empty one if it doesn't exist)
#   tools/release-state.sh push DIR MESSAGE      commit everything in DIR and push, retrying
set -euo pipefail
branch=release-state
export GIT_AUTHOR_NAME="zynthian-ease release" GIT_COMMITTER_NAME="zynthian-ease release"
export GIT_AUTHOR_EMAIL="41898282+github-actions[bot]@users.noreply.github.com"
export GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
cmd=${1:-} dir=${2:-}
[[ -n $cmd && -n $dir ]] || { sed -n '2,/^set /{/^set /d;s/^# \{0,1\}//;p}' "$0"; exit 2; }

case $cmd in
checkout)
	if git fetch -q origin "+refs/heads/$branch:refs/remotes/origin/$branch" 2>/dev/null; then
		git worktree add -q --detach "$dir" "origin/$branch"
	else
		git worktree add -q --detach "$dir" HEAD
		git -C "$dir" checkout -q --orphan "$branch"
		git -C "$dir" rm -rq --cached .
		git -C "$dir" clean -fdxq
		printf '%s\n' "The state of zynthian-ease releases in flight (tools/release-state.sh, releases/README.md)." >"$dir/README"
	fi
	;;
push)
	msg=${3:?message}
	git -C "$dir" add -A
	if git -C "$dir" diff --cached --quiet; then
		echo "release-state: nothing to commit"
		exit 0
	fi
	git -C "$dir" commit -qm "$msg"
	for i in 1 2 3 4 5 6; do
		if git -C "$dir" push -q origin "HEAD:refs/heads/$branch"; then
			echo "release-state: pushed ($msg)"
			exit 0
		fi
		sleep $((i * 3 + RANDOM % 5))
		git -C "$dir" fetch -q origin "+refs/heads/$branch:refs/remotes/origin/$branch"
		git -C "$dir" rebase -q "origin/$branch" || { git -C "$dir" rebase --abort; exit 1; }
	done
	echo "release-state: giving up" >&2
	exit 1
	;;
*)
	echo "release-state: unknown command $cmd" >&2
	exit 2
	;;
esac
