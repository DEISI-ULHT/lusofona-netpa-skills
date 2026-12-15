// Verifica cada skill em skills/<nome>/:
//  - o cabeçalho do SKILL.md é YAML válido, lido com o parser `yaml`, o mesmo
//    do instalador `npx skills`: um cabeçalho que não passa aqui faz com que a
//    skill seja ignorada sem aviso ao instalar;
//  - tem `name` igual ao nome da pasta e `description` com 1 a 1024 caracteres
//    (as regras da especificação Agent Skills, agentskills.io);
//  - tem README.md e está na lista de skills do README.md da raiz.
//
// Uso (na raiz do repositório, uma vez `npm install --no-save yaml@2`):
//     node partilhado/verificar_skills.mjs
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseDocument } from "yaml";

const raiz = fileURLToPath(new URL("..", import.meta.url));
const readmeRaiz = readFileSync(join(raiz, "README.md"), "utf8");
const erros = [];

const skills = readdirSync(join(raiz, "skills"), { withFileTypes: true })
  .filter((e) => e.isDirectory())
  .map((e) => e.name)
  .sort();

for (const nome of skills) {
  const pasta = `skills/${nome}`;
  const skillMd = join(raiz, pasta, "SKILL.md");
  if (!existsSync(skillMd)) {
    erros.push(`${pasta}: não tem SKILL.md`);
    continue;
  }

  const bloco = readFileSync(skillMd, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!bloco) {
    erros.push(`${pasta}/SKILL.md: sem cabeçalho (--- ... ---) no início`);
  } else {
    const doc = parseDocument(bloco[1], { strict: true, uniqueKeys: true });
    if (doc.errors.length > 0) {
      erros.push(`${pasta}/SKILL.md: cabeçalho inválido: ${doc.errors[0].message.split("\n")[0]}`);
    } else {
      const dados = doc.toJS() ?? {};
      if (dados.name !== nome) {
        erros.push(`${pasta}/SKILL.md: \`name\` tem de ser "${nome}" (o nome da pasta), é ${JSON.stringify(dados.name)}`);
      }
      const descricao = typeof dados.description === "string" ? dados.description.trim() : "";
      if (!descricao) {
        erros.push(`${pasta}/SKILL.md: falta \`description\``);
      } else if (descricao.length > 1024) {
        erros.push(`${pasta}/SKILL.md: \`description\` com ${descricao.length} caracteres (máximo 1024)`);
      }
    }
  }

  if (!existsSync(join(raiz, pasta, "README.md"))) {
    erros.push(`${pasta}: não tem README.md`);
  }
  if (!readmeRaiz.includes(`](${pasta}/README.md)`)) {
    erros.push(`${pasta}: não está na lista de skills do README.md`);
  }
}

if (erros.length > 0) {
  console.error(erros.join("\n"));
  console.error(
    `\n${erros.length} erro(s). Num cabeçalho, ponha entre aspas os valores com ": " ` +
      "ou que comecem por um carácter especial do YAML.",
  );
  process.exit(1);
}
console.log(`${skills.length} skills verificadas.`);
