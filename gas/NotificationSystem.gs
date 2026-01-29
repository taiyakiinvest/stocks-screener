/**
 * 自動通知システム - Google Apps Script
 *
 * このスクリプトは以下の機能を提供します：
 * 1. ポイントサイト（ハピタス、モッピー）の還元率監視
 * 2. 買取価格の監視（モバステ等）
 * 3. LINE Notifyによる通知
 *
 * 使用方法：
 * 1. LINE Notifyでトークンを取得
 * 2. スクリプトプロパティに設定を保存
 * 3. トリガーを設定して定期実行
 */

// =====================================
// 設定値（スクリプトプロパティから読み込み）
// =====================================

/**
 * 初期設定を行う関数
 * 最初に1回だけ実行してください
 */
function setupProperties() {
  const scriptProperties = PropertiesService.getScriptProperties();

  // LINE Notifyトークン（https://notify-bot.line.me/ja/ で取得）
  scriptProperties.setProperty('LINE_NOTIFY_TOKEN', 'YOUR_LINE_NOTIFY_TOKEN_HERE');

  // 監視設定をJSON形式で保存
  const monitoringConfig = {
    // ポイントサイト監視設定
    pointSites: [
      {
        name: 'SBI証券（ハピタス）',
        url: 'https://hapitas.jp/item/detail/itemid/XXXXX',
        threshold: 25000,  // 25,000pt以上で通知
        type: 'point'
      },
      {
        name: 'SBI証券（モッピー）',
        url: 'https://pc.moppy.jp/ad/detail/XXXXX',
        threshold: 25000,
        type: 'point'
      },
      {
        name: 'JCB Biz',
        url: 'https://hapitas.jp/item/detail/itemid/XXXXX',
        threshold: 45000,  // 4.5万円以上で通知
        type: 'point'
      }
    ],
    // 買取価格監視設定
    buybackSites: [
      {
        name: 'iPhone 17 Pro（モバステ）',
        url: 'https://example.com/buyback/iphone17pro',
        basePrice: 180000,   // 定価
        threshold: 5000,     // 定価+5,000円以上で通知
        type: 'buyback'
      }
    ]
  };

  scriptProperties.setProperty('MONITORING_CONFIG', JSON.stringify(monitoringConfig));

  Logger.log('設定が完了しました。LINE_NOTIFY_TOKENを実際のトークンに置き換えてください。');
}

// =====================================
// LINE Notify通知機能
// =====================================

/**
 * LINE Notifyでメッセージを送信
 * @param {string} message - 送信するメッセージ
 * @returns {boolean} 送信成功/失敗
 */
function sendLineNotify(message) {
  const token = PropertiesService.getScriptProperties().getProperty('LINE_NOTIFY_TOKEN');

  if (!token || token === 'YOUR_LINE_NOTIFY_TOKEN_HERE') {
    Logger.log('エラー: LINE Notifyトークンが設定されていません');
    return false;
  }

  const options = {
    method: 'post',
    headers: {
      'Authorization': 'Bearer ' + token
    },
    payload: {
      message: message
    }
  };

  try {
    const response = UrlFetchApp.fetch('https://notify-api.line.me/api/notify', options);
    const responseCode = response.getResponseCode();

    if (responseCode === 200) {
      Logger.log('LINE通知送信成功');
      return true;
    } else {
      Logger.log('LINE通知送信失敗: ' + responseCode);
      return false;
    }
  } catch (error) {
    Logger.log('LINE通知エラー: ' + error.toString());
    return false;
  }
}

/**
 * テスト用：LINE通知のテスト送信
 */
function testLineNotify() {
  const testMessage = '\n【テスト通知】\n自動通知システムが正常に動作しています。\n' +
                      '送信日時: ' + new Date().toLocaleString('ja-JP');
  sendLineNotify(testMessage);
}

// =====================================
// Webスクレイピング機能
// =====================================

/**
 * URLからHTMLを取得
 * @param {string} url - 取得するURL
 * @returns {string|null} HTML文字列またはnull
 */
function fetchHtml(url) {
  const options = {
    method: 'get',
    muteHttpExceptions: true,
    headers: {
      'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
  };

  try {
    const response = UrlFetchApp.fetch(url, options);
    const responseCode = response.getResponseCode();

    if (responseCode === 200) {
      return response.getContentText();
    } else if (responseCode === 404) {
      // 案件終了の可能性
      return 'PAGE_NOT_FOUND';
    } else {
      Logger.log('HTTP エラー: ' + responseCode + ' - ' + url);
      return null;
    }
  } catch (error) {
    Logger.log('取得エラー: ' + error.toString());
    return null;
  }
}

/**
 * HTMLからポイント数を抽出（サイトごとにカスタマイズが必要）
 * @param {string} html - HTML文字列
 * @param {string} siteName - サイト名
 * @returns {number|null} ポイント数またはnull
 */
function extractPointValue(html, siteName) {
  // ハピタスの例（実際のHTML構造に合わせて調整が必要）
  if (siteName.includes('ハピタス')) {
    // 例: <span class="point">25,000</span>pt
    const match = html.match(/<span[^>]*class="[^"]*point[^"]*"[^>]*>([0-9,]+)<\/span>/i);
    if (match) {
      return parseInt(match[1].replace(/,/g, ''), 10);
    }
  }

  // モッピーの例
  if (siteName.includes('モッピー')) {
    // 例: <span class="point-num">25,000</span>P
    const match = html.match(/<span[^>]*class="[^"]*point-num[^"]*"[^>]*>([0-9,]+)<\/span>/i);
    if (match) {
      return parseInt(match[1].replace(/,/g, ''), 10);
    }
  }

  // 汎用パターン（数字を含むポイント表記を探す）
  const genericMatch = html.match(/([0-9,]+)\s*(pt|ポイント|P)/i);
  if (genericMatch) {
    return parseInt(genericMatch[1].replace(/,/g, ''), 10);
  }

  return null;
}

/**
 * HTMLから買取価格を抽出
 * @param {string} html - HTML文字列
 * @returns {number|null} 買取価格またはnull
 */
function extractBuybackPrice(html) {
  // 一般的な価格パターン
  // 例: ¥185,000 または 185,000円
  const match = html.match(/[¥￥]?\s*([0-9,]+)\s*円?/);
  if (match) {
    return parseInt(match[1].replace(/,/g, ''), 10);
  }
  return null;
}

// =====================================
// 監視ロジック
// =====================================

/**
 * ポイントサイトを監視して条件を満たしたら通知
 * @param {Object} site - 監視対象サイト情報
 * @returns {Object|null} 通知が必要な場合は結果オブジェクト
 */
function checkPointSite(site) {
  const html = fetchHtml(site.url);

  if (html === 'PAGE_NOT_FOUND') {
    return {
      type: 'alert',
      name: site.name,
      message: '案件が終了した可能性があります（ページが見つかりません）'
    };
  }

  if (!html) {
    return null;
  }

  const currentPoint = extractPointValue(html, site.name);

  if (currentPoint === null) {
    Logger.log(site.name + ': ポイント数を取得できませんでした');
    return null;
  }

  Logger.log(site.name + ': 現在 ' + currentPoint + 'pt (閾値: ' + site.threshold + 'pt)');

  if (currentPoint >= site.threshold) {
    return {
      type: 'high_point',
      name: site.name,
      currentValue: currentPoint,
      threshold: site.threshold,
      url: site.url
    };
  }

  return null;
}

/**
 * 買取価格を監視
 * @param {Object} site - 監視対象サイト情報
 * @returns {Object|null} 通知が必要な場合は結果オブジェクト
 */
function checkBuybackSite(site) {
  const html = fetchHtml(site.url);

  if (!html || html === 'PAGE_NOT_FOUND') {
    return null;
  }

  const currentPrice = extractBuybackPrice(html);

  if (currentPrice === null) {
    Logger.log(site.name + ': 価格を取得できませんでした');
    return null;
  }

  const targetPrice = site.basePrice + site.threshold;
  const profit = currentPrice - site.basePrice;

  Logger.log(site.name + ': 現在 ¥' + currentPrice + ' (利益: ¥' + profit + ')');

  if (currentPrice >= targetPrice) {
    return {
      type: 'high_buyback',
      name: site.name,
      currentValue: currentPrice,
      basePrice: site.basePrice,
      profit: profit,
      url: site.url
    };
  }

  return null;
}

// =====================================
// メイン実行関数
// =====================================

/**
 * メインの監視関数（トリガーで定期実行）
 */
function runMonitoring() {
  const configJson = PropertiesService.getScriptProperties().getProperty('MONITORING_CONFIG');

  if (!configJson) {
    Logger.log('エラー: 監視設定がありません。setupProperties()を実行してください。');
    return;
  }

  const config = JSON.parse(configJson);
  const notifications = [];

  // ポイントサイトをチェック
  if (config.pointSites) {
    for (const site of config.pointSites) {
      const result = checkPointSite(site);
      if (result) {
        notifications.push(result);
      }
      // レートリミット対策：1秒待機
      Utilities.sleep(1000);
    }
  }

  // 買取サイトをチェック
  if (config.buybackSites) {
    for (const site of config.buybackSites) {
      const result = checkBuybackSite(site);
      if (result) {
        notifications.push(result);
      }
      Utilities.sleep(1000);
    }
  }

  // 通知を送信
  if (notifications.length > 0) {
    sendNotifications(notifications);
  } else {
    Logger.log('通知対象はありませんでした。');
  }
}

/**
 * 通知メッセージを作成して送信
 * @param {Array} notifications - 通知リスト
 */
function sendNotifications(notifications) {
  let message = '\n【自動監視アラート】\n';
  message += '検出日時: ' + new Date().toLocaleString('ja-JP') + '\n';
  message += '━━━━━━━━━━━━━━\n';

  for (const notif of notifications) {
    if (notif.type === 'high_point') {
      message += '\n★ 高還元案件検出！\n';
      message += '案件: ' + notif.name + '\n';
      message += '現在: ' + notif.currentValue.toLocaleString() + 'pt\n';
      message += '(閾値: ' + notif.threshold.toLocaleString() + 'pt)\n';
    } else if (notif.type === 'high_buyback') {
      message += '\n★ 高価買取検出！\n';
      message += '商品: ' + notif.name + '\n';
      message += '買取価格: ¥' + notif.currentValue.toLocaleString() + '\n';
      message += '利益: ¥' + notif.profit.toLocaleString() + '\n';
    } else if (notif.type === 'alert') {
      message += '\n⚠ 注意\n';
      message += notif.name + '\n';
      message += notif.message + '\n';
    }
  }

  sendLineNotify(message);
}

// =====================================
// スプレッドシート連携（履歴保存）
// =====================================

/**
 * 監視結果をスプレッドシートに記録
 * @param {string} siteName - サイト名
 * @param {number} value - 値
 */
function logToSpreadsheet(siteName, value) {
  const spreadsheetId = PropertiesService.getScriptProperties().getProperty('SPREADSHEET_ID');

  if (!spreadsheetId) {
    Logger.log('スプレッドシートIDが設定されていません');
    return;
  }

  try {
    const ss = SpreadsheetApp.openById(spreadsheetId);
    let sheet = ss.getSheetByName('監視ログ');

    if (!sheet) {
      sheet = ss.insertSheet('監視ログ');
      sheet.appendRow(['日時', 'サイト名', '値']);
    }

    sheet.appendRow([new Date(), siteName, value]);
  } catch (error) {
    Logger.log('スプレッドシート記録エラー: ' + error.toString());
  }
}

/**
 * 過去の最高値を取得
 * @param {string} siteName - サイト名
 * @returns {number|null} 過去最高値
 */
function getHistoricalMax(siteName) {
  const spreadsheetId = PropertiesService.getScriptProperties().getProperty('SPREADSHEET_ID');

  if (!spreadsheetId) {
    return null;
  }

  try {
    const ss = SpreadsheetApp.openById(spreadsheetId);
    const sheet = ss.getSheetByName('監視ログ');

    if (!sheet) {
      return null;
    }

    const data = sheet.getDataRange().getValues();
    let maxValue = 0;

    for (let i = 1; i < data.length; i++) {
      if (data[i][1] === siteName && data[i][2] > maxValue) {
        maxValue = data[i][2];
      }
    }

    return maxValue > 0 ? maxValue : null;
  } catch (error) {
    Logger.log('履歴取得エラー: ' + error.toString());
    return null;
  }
}

// =====================================
// トリガー設定
// =====================================

/**
 * 1時間ごとの自動実行トリガーを設定
 */
function createHourlyTrigger() {
  // 既存のトリガーを削除
  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    if (trigger.getHandlerFunction() === 'runMonitoring') {
      ScriptApp.deleteTrigger(trigger);
    }
  }

  // 新しいトリガーを作成
  ScriptApp.newTrigger('runMonitoring')
    .timeBased()
    .everyHours(1)
    .create();

  Logger.log('1時間ごとのトリガーを設定しました');
}

/**
 * 毎日特定時刻の自動実行トリガーを設定
 * @param {number} hour - 実行時刻（0-23）
 */
function createDailyTrigger(hour) {
  hour = hour || 9; // デフォルト: 毎朝9時

  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    if (trigger.getHandlerFunction() === 'runMonitoring') {
      ScriptApp.deleteTrigger(trigger);
    }
  }

  ScriptApp.newTrigger('runMonitoring')
    .timeBased()
    .atHour(hour)
    .everyDays(1)
    .create();

  Logger.log('毎日 ' + hour + '時のトリガーを設定しました');
}

/**
 * 全てのトリガーを削除
 */
function deleteAllTriggers() {
  const triggers = ScriptApp.getProjectTriggers();
  for (const trigger of triggers) {
    ScriptApp.deleteTrigger(trigger);
  }
  Logger.log('全てのトリガーを削除しました');
}
