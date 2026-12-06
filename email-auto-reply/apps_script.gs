// Google Apps Script version: runs inside the Gmail account itself, 24/7, no PC or app password.
// Paste into script.google.com while signed in as the replying account, set WATCH_SENDER,
// run setup() once and approve access.

const WATCH_SENDER = 'sender@example.com'; // address whose emails get the auto-reply
const REPLY_TEXT = 'send all';
const LABEL = 'AutoReplied';

function setup() {
  PropertiesService.getScriptProperties().setProperty('START', String(Date.now()));
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('checkMail').timeBased().everyMinutes(1).create();
  GmailApp.getUserLabelByName(LABEL) || GmailApp.createLabel(LABEL);
}

function checkMail() {
  const start = Number(PropertiesService.getScriptProperties().getProperty('START'));
  const label = GmailApp.getUserLabelByName(LABEL) || GmailApp.createLabel(LABEL);
  const threads = GmailApp.search(`from:${WATCH_SENDER} is:unread -label:${LABEL} newer_than:2d`, 0, 3);
  for (const thread of threads) {
    const msgs = thread.getMessages().filter(m =>
      m.isUnread() && m.getFrom().toLowerCase().includes(WATCH_SENDER) && m.getDate().getTime() > start);
    if (msgs.length === 0) { thread.addLabel(label); continue; }
    Utilities.sleep((60 + Math.floor(Math.random() * 31)) * 1000); // random 60-90 s
    msgs[msgs.length - 1].reply(REPLY_TEXT);
    thread.markRead();
    thread.addLabel(label);
  }
}
