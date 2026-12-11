/**
 * TamilBridge Zero-DB Operations Monitor, Analytics & Lead Sheet (Google Apps Script)
 * Deploy as a Web App attached to a Google Sheet ("Execute as: Me", "Who has access: Anyone").
 * Tabs auto-created:
 *   1) "Upload_Log"       - Daily Slot 1-5 status, QA score, IG/FB URLs, errors
 *   2) "Daily_Analytics"  - Account followers, views, reach, saves, shares, country JSON
 *   3) "Market_Scorecard" - Per-language aggregate (Views, Saves/1k, Shares/1k, Follows)
 *   4) "Subscribers"      - Email + native language + country from /free-guide & /courses
 */

function _getOrCreateSheet(ss, name, headers) {
  var sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
  }
  if (sheet.getLastRow() === 0 && headers && headers.length) {
    sheet.appendRow(headers);
  }
  return sheet;
}

function doPost(e) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var data = JSON.parse(e.postData.contents);

  if (data.type === 'upload_log') {
    var sheet = _getOrCreateSheet(ss, 'Upload_Log', [
      'Timestamp', 'Date', 'Slot', 'Format', 'Lesson ID', 'Language',
      'QA Score', 'Status', 'IG URL', 'FB URL', 'Error'
    ]);
    sheet.appendRow([
      new Date(),
      data.run_date || '',
      data.slot_number || '',
      data.format || '',
      data.lesson_id || '',
      data.language_code || '',
      data.qa_score || '',
      data.status || '',
      data.ig_post_url || '',
      data.fb_post_url || '',
      data.error_message || ''
    ]);
  } else if (data.type === 'analytics_snapshot') {
    var aSheet = _getOrCreateSheet(ss, 'Daily_Analytics', [
      'Date', 'IG Followers', 'FB Followers', 'Posts Synced',
      'Total Views', 'Total Reach', 'Total Saves', 'Total Shares',
      'Saves Per 1k', 'Shares Per 1k', 'Country Breakdown'
    ]);
    var views = Number(data.total_views || 0);
    var saves = Number(data.total_saves || 0);
    var shares = Number(data.total_shares || 0);
    var saves1k = views > 0 ? ((saves / views) * 1000).toFixed(2) : '0.00';
    var shares1k = views > 0 ? ((shares / views) * 1000).toFixed(2) : '0.00';

    aSheet.appendRow([
      data.date || new Date(),
      data.ig_followers || 0,
      data.fb_followers || 0,
      data.posts_synced || 0,
      views,
      data.total_reach || 0,
      saves,
      shares,
      saves1k,
      shares1k,
      JSON.stringify(data.country_breakdown || {})
    ]);

    if (Array.isArray(data.language_breakdown)) {
      var mSheet = _getOrCreateSheet(ss, 'Market_Scorecard', [
        'Date', 'Language', 'Posts', 'Views', 'Reach', 'Saves', 'Shares', 'Comments', 'Saves/1k', 'Shares/1k'
      ]);
      data.language_breakdown.forEach(function(item) {
        var v = Number(item.views || 0);
        mSheet.appendRow([
          data.date || new Date(),
          item.language_code || '',
          item.posts || 0,
          v,
          item.reach || 0,
          item.saves || 0,
          item.shares || 0,
          item.comments || 0,
          v > 0 ? ((Number(item.saves || 0) / v) * 1000).toFixed(2) : '0.00',
          v > 0 ? ((Number(item.shares || 0) / v) * 1000).toFixed(2) : '0.00'
        ]);
      });
    }
  } else if (data.type === 'subscriber') {
    var sSheet = _getOrCreateSheet(ss, 'Subscribers', [
      'Timestamp', 'Name', 'Email', 'Native Language', 'Country', 'PDF Unlocked', 'Course Waitlist'
    ]);
    sSheet.appendRow([
      new Date(),
      data.name || '',
      data.email || '',
      data.native_language || 'en',
      data.country || '',
      data.pdf_downloaded ? 'YES' : 'NO',
      data.course_waitlist ? 'YES' : 'NO'
    ]);
  }

  return ContentService
    .createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}

function _sheetToObjects(sheet, limit) {
  if (!sheet || sheet.getLastRow() < 2) return [];
  var values = sheet.getDataRange().getValues();
  var headers = values[0];
  var rows = values.slice(1);
  if (limit && rows.length > limit) {
    rows = rows.slice(rows.length - limit);
  }
  return rows.reverse().map(function(row) {
    var obj = {};
    headers.forEach(function(h, idx) { obj[h] = row[idx]; });
    return obj;
  });
}

function doGet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var payload = {
    runs: _sheetToObjects(ss.getSheetByName('Upload_Log'), 40),
    analytics: _sheetToObjects(ss.getSheetByName('Daily_Analytics'), 30),
    markets: _sheetToObjects(ss.getSheetByName('Market_Scorecard'), 70),
    subscribers_count: Math.max(0, (ss.getSheetByName('Subscribers') ? ss.getSheetByName('Subscribers').getLastRow() - 1 : 0))
  };
  return ContentService
    .createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Optional daily 10:00 PM summary email trigger
 */
function sendDailyHealthEmail() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('Upload_Log');
  if (!sheet || sheet.getLastRow() < 2) return;

  var todayStr = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  var rows = sheet.getDataRange().getValues().slice(1);
  var todayRows = rows.filter(function(r) { return String(r[1]).indexOf(todayStr) === 0; });

  var body = 'TamilBridge Daily Automation Report (' + todayStr + ')\n\n';
  body += 'Runs today: ' + todayRows.length + ' / 5 slots\n\n';
  todayRows.forEach(function(r) {
    body += 'Slot ' + r[2] + ' [' + r[3] + ' | ' + r[5] + '] -> ' + r[7] +
            (r[10] ? (' | Error: ' + r[10]) : '') + '\n';
  });

  MailApp.sendEmail(Session.getActiveUser().getEmail(), 'TamilBridge Daily Upload Monitor', body);
}
