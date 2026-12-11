/// <reference types="cypress" />

const runId = Cypress.env('runId');
// const runId = 402;
const dataDir = 'cypress/e2e/data';
const queueFile = `${dataDir}/queue/queue-${runId}.json`;
const statusFile = `${dataDir}/queue/status-${runId}.json`;
const logDir = `${dataDir}/log/${runId}`;
const rawHtmlDir = `${dataDir}/output-html/${runId}`;

Cypress.on('uncaught:exception', (err, runnable) => {
  if (err.message.includes('ResizeObserver loop')) {
    return false;
  }
});

describe('Fetch html', () => {
  it('Get accounts from queue, fetches html', () => {
    const updatedAccounts = [];
    cy.readFile(queueFile).then((data) => {
      data.forEach((account) => {
        cy.log(`Fetching html for account ${account.url}`);
        account.status = 'ERROR';
        cy.visit(account.url);
        // cy.get("[class*='UpdateButton_refresh']").contains('Data updated');
        cy.wait(5000);
        account.status = 'PARSING';
        cy.get('body').then((doc) => {
          cy.writeFile(
            `${rawHtmlDir}/${account.fileName}`,
            doc[0].outerHTML,
            'utf8'
          );
        });
        updatedAccounts.push(account);
      });
    });
    cy.writeFile(statusFile, updatedAccounts, 'utf8');
  });
});
