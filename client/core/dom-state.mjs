// Live regions must not re-announce identical text on every state poll.
export function setText(node, value) {
 if (node.textContent !== value) node.textContent = value;
}
export function setHidden(node, hidden) {
 if (node.hidden !== hidden) node.hidden = hidden;
}
