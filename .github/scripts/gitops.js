// Commandes GitOps de modération d'Aurdinater, appelées par .github/workflows/gitops.yml.
// Le code exécuté est toujours celui de la branche main (jamais celui d'une PR).
const fs = require("fs");

const AIDE = `### Commandes Aurdinater

| Commande | Où | Effet |
|---|---|---|
| \`/relire\` | PR | Le modérateur s'assigne la relecture (label \`en-relecture\`) |
| \`/approuver\` | PR | Approuve la contribution (label \`approuve\`) |
| \`/corriger <motif>\` | PR | Demande des modifications (label \`a-corriger\`) |
| \`/publier\` | PR | Fusionne la PR approuvée dont la CI est verte, puis publie le site |
| \`/refuser <motif>\` | PR / issue | Ferme avec un refus motivé |
| \`/convertir\` | Issue | Transforme une proposition en pull request |
| \`/aide\` | partout | Affiche cette aide (ouverte à tous) |

Les commandes de modération sont réservées aux conservateurs listés dans \`.github/MODERATEURS\`.
Guide de contribution : [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md).`;

function moderateurs() {
  return fs.readFileSync(".github/MODERATEURS", "utf8")
    .split("\n").map(l => l.trim()).filter(l => l && !l.startsWith("#"));
}

function analyser(corps) {
  const m = corps.trim().match(/^\/([a-z]+)(?:[ \t]+(.*))?/);
  return m ? { commande: m[1], argument: (m[2] || "").trim() } : null;
}

module.exports = async ({ github, context, core }) => {
  const { owner, repo } = context.repo;
  const { issue, comment } = context.payload;
  const numero = issue.number;
  const estPR = Boolean(issue.pull_request);
  const acteur = comment.user.login;

  const cmd = analyser(comment.body);
  if (!cmd) return;

  const repondre = body => github.rest.issues.createComment({ owner, repo, issue_number: numero, body });
  const reagir = content => github.rest.reactions.createForIssueComment({ owner, repo, comment_id: comment.id, content });
  const ajouterLabels = labels => github.rest.issues.addLabels({ owner, repo, issue_number: numero, labels });
  const retirerLabel = name => github.rest.issues.removeLabel({ owner, repo, issue_number: numero, name }).catch(() => {});

  const COMMANDES = ["aide", "relire", "approuver", "corriger", "publier", "refuser", "convertir"];
  if (!COMMANDES.includes(cmd.commande)) return;

  if (cmd.commande === "aide") {
    await reagir("+1");
    return repondre(AIDE);
  }

  if (!moderateurs().includes(acteur)) {
    await reagir("-1");
    return repondre(`@${acteur} la commande \`/${cmd.commande}\` est réservée aux modérateurs. Tapez \`/aide\` pour la liste des commandes.`);
  }

  const reserveePR = ["relire", "approuver", "corriger", "publier"];
  if (reserveePR.includes(cmd.commande) && !estPR) {
    return repondre(`La commande \`/${cmd.commande}\` ne s'utilise que sur une pull request.`);
  }

  switch (cmd.commande) {
    case "relire":
      await github.rest.issues.addAssignees({ owner, repo, issue_number: numero, assignees: [acteur] });
      await ajouterLabels(["en-relecture"]);
      break;

    case "approuver":
      await retirerLabel("a-corriger");
      await ajouterLabels(["approuve"]);
      await repondre(`✅ Contribution approuvée par @${acteur}. Un modérateur peut maintenant la publier avec \`/publier\`.`);
      break;

    case "corriger":
      if (!cmd.argument) return repondre("Précisez le motif : `/corriger <ce qu'il faut modifier>`.");
      await retirerLabel("approuve");
      await ajouterLabels(["a-corriger"]);
      await repondre(`✏️ @${issue.user.login}, des modifications sont demandées par @${acteur} :\n\n> ${cmd.argument}\n\nPoussez vos corrections sur la même branche : la validation se relancera automatiquement.`);
      break;

    case "publier": {
      const { data: pr } = await github.rest.pulls.get({ owner, repo, pull_number: numero });
      if (pr.state !== "open") return repondre("Cette pull request n'est plus ouverte.");
      if (!pr.labels.some(l => l.name === "approuve")) {
        return repondre("❌ Publication impossible : la contribution doit d'abord être approuvée (`/approuver`).");
      }
      const { data: checks } = await github.rest.checks.listForRef({ owner, repo, ref: pr.head.sha });
      const validation = checks.check_runs.filter(r => r.name === "Valider et générer un aperçu");
      // Une PR issue de /convertir n'a pas de check (ouverte par GITHUB_TOKEN) : on se fie alors au label ci-ok
      const valide = validation.length
        ? validation.every(r => r.conclusion === "success")
        : pr.labels.some(l => l.name === "ci-ok");
      if (!valide) {
        return repondre("❌ Publication impossible : la validation automatique n'est pas (encore) au vert.");
      }
      await github.rest.pulls.merge({
        owner, repo, pull_number: numero, merge_method: "squash",
        commit_title: `${pr.title} (#${numero})`,
      });
      // Une fusion faite avec GITHUB_TOKEN ne déclenche pas les workflows : on lance le déploiement.
      await github.rest.actions.createWorkflowDispatch({ owner, repo, workflow_id: "deploy.yml", ref: "main" });
      await retirerLabel("en-relecture");
      await repondre(`🚀 Fusionnée par @${acteur}. Le site sera en ligne d'ici une à deux minutes. Merci @${issue.user.login} !`);
      break;
    }

    case "refuser":
      if (!cmd.argument) return repondre("Précisez le motif : `/refuser <motif>`.");
      await ajouterLabels(["refuse"]);
      await repondre(`Merci @${issue.user.login} pour cette proposition. Elle n'est malheureusement pas retenue :\n\n> ${cmd.argument}\n\nLes règles de publication sont détaillées dans [CONTRIBUTING.md](../blob/main/CONTRIBUTING.md).`);
      if (estPR) {
        await github.rest.pulls.update({ owner, repo, pull_number: numero, state: "closed" });
      } else {
        await github.rest.issues.update({ owner, repo, issue_number: numero, state: "closed", state_reason: "not_planned" });
      }
      break;

    case "convertir":
      if (estPR) return repondre("La commande `/convertir` s'utilise sur une issue de proposition.");
      if (!issue.labels.some(l => l.name === "proposition")) {
        return repondre("Seules les propositions créées avec le formulaire « Exposer une panne » (label `proposition`) peuvent être converties.");
      }
      // La conversion elle-même est réalisée par les étapes suivantes du workflow.
      core.setOutput("convertir", "true");
      break;
  }
  await reagir("rocket");
};
