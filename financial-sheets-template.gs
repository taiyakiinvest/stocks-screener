/**
 * Financial Sheets Template - Google Apps Script
 *
 * 使い方:
 * 1. 新規 Google スプレッドシートを開く
 * 2. 拡張機能 → Apps Script を開く
 * 3. このコード全体をコピー＆ペースト
 * 4. 保存してから「setupTemplate」関数を実行
 * 5. 初回は権限承認が必要（許可する）
 */

function setupTemplate() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // 既存シートを削除（Sheet1以外）
  const existingSheets = ss.getSheets();

  // 必須シート名（順番通り）
  const sheetNames = [
    'SETTINGS',
    'UNIVERSE',
    'TDNET_RAW',
    'EVENT_A_BUYBACK',
    'EVENT_C_HOLDER',
    'EVENT_B_PARENT',
    'EVENT_D_PROGRESS',
    'PICKUP_A',
    'PICKUP_C'
  ];

  // 全シートを作成
  sheetNames.forEach(name => {
    let sheet = ss.getSheetByName(name);
    if (!sheet) {
      sheet = ss.insertSheet(name);
    }
  });

  // 各シートをセットアップ
  setupSettings(ss);
  setupUniverse(ss);
  setupTdnetRaw(ss);
  setupEventABuyback(ss);
  setupEventCHolder(ss);
  setupEventBParent(ss);
  setupEventDProgress(ss);
  setupPickupA(ss);
  setupPickupC(ss);

  // 不要なデフォルトシートを削除
  const defaultSheet = ss.getSheetByName('シート1') || ss.getSheetByName('Sheet1');
  if (defaultSheet && ss.getSheets().length > 1) {
    ss.deleteSheet(defaultSheet);
  }

  // シート順序を整理
  sheetNames.forEach((name, index) => {
    const sheet = ss.getSheetByName(name);
    if (sheet) {
      ss.setActiveSheet(sheet);
      ss.moveActiveSheet(index + 1);
    }
  });

  // 動作確認用テストデータを挿入
  insertTestData(ss);

  SpreadsheetApp.flush();
  SpreadsheetApp.getUi().alert('テンプレート作成完了！\n\n動作確認用のテストデータを挿入しました。\n各シートを確認してください。');
}

function setupSettings(ss) {
  const sheet = ss.getSheetByName('SETTINGS');
  sheet.clear();

  // ヘッダーとデータ
  const data = [
    ['key', 'value'],
    ['PBR_MAX_A', 0.8],
    ['PBR_MAX_B', 0.8],
    ['PBR_MAX_C', 1.0],
    ['PBR_MAX_D', 1.0],
    ['EQUITY_MIN', 50],
    ['NETDEBT_MAX', 0],
    ['MAX_ROWS', 2000]
  ];

  sheet.getRange(1, 1, data.length, 2).setValues(data);

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange(1, 1, 1, 2);
  headerRange.setBackground('#4a86e8');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 列幅調整
  sheet.setColumnWidth(1, 150);
  sheet.setColumnWidth(2, 100);
}

function setupUniverse(ss) {
  const sheet = ss.getSheetByName('UNIVERSE');
  sheet.clear();

  // ヘッダー（A〜Q列）
  const headers = [
    'code',           // A
    'name',           // B
    'sector',         // C (予備)
    'market',         // D (予備)
    'PBR',            // E
    'PER',            // F (予備)
    '自己資本比率',    // G
    '純有利子負債/時価総額', // H
    'memo',           // I (予備)
    'A_E2?',          // J
    'B_flag',         // K
    'C_flag',         // L
    'D_flag',         // M
    'A_hit',          // N
    'B_hit',          // O
    'C_hit',          // P
    'D_hit'           // Q
  ];

  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);

  // J2: A_E2?（自己株買いE=2の存在チェック）
  sheet.getRange('J2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N(IFERROR(COUNTIFS(EVENT_A_BUYBACK!$A$2:$A$2000,A2:A2000,EVENT_A_BUYBACK!$D$2:$D$2000,2),0)>0)))'
  );

  // K2: B_flag（親子上場）
  sheet.getRange('K2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N(IFERROR(COUNTIF(EVENT_B_PARENT!$A$2:$A$2000,A2:A2000),0)>0)))'
  );

  // L2: C_flag（大量保有）
  sheet.getRange('L2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N(IFERROR(COUNTIF(EVENT_C_HOLDER!$A$2:$A$2000,A2:A2000),0)>0)))'
  );

  // M2: D_flag（進捗）
  sheet.getRange('M2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N(IFERROR(COUNTIF(EVENT_D_PROGRESS!$A$2:$A$2000,A2:A2000),0)>0)))'
  );

  // N2: A_hit（自己株買いE=2 かつ財務条件）
  sheet.getRange('N2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N((J2:J2000=1)*(H2:H2000<=SETTINGS!$B$7)*(E2:E2000<=SETTINGS!$B$2)*(G2:G2000>=SETTINGS!$B$6))))'
  );

  // O2: B_hit（親子上場レーン）
  sheet.getRange('O2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N((K2:K2000=1)*(E2:E2000<=SETTINGS!$B$3))))'
  );

  // P2: C_hit（大量保有レーン）
  sheet.getRange('P2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N((L2:L2000=1)*(E2:E2000<=SETTINGS!$B$4))))'
  );

  // Q2: D_hit（進捗レーン）
  sheet.getRange('Q2').setFormula(
    '=ARRAYFORMULA(IF(A2:A2000="","",N((M2:M2000=1)*(E2:E2000<=SETTINGS!$B$5))))'
  );

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange(1, 1, 1, headers.length);
  headerRange.setBackground('#4a86e8');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 計算列の背景色（薄いグレー）
  sheet.getRange('J1:Q1').setBackground('#f3f3f3');
  sheet.getRange('J1:Q1').setFontColor('#666666');

  // 列幅調整
  sheet.setColumnWidth(1, 60);   // code
  sheet.setColumnWidth(2, 150);  // name
  sheet.setColumnWidth(5, 60);   // PBR
  sheet.setColumnWidth(7, 100);  // 自己資本比率
  sheet.setColumnWidth(8, 150);  // 純有利子負債/時価総額
  for (let i = 10; i <= 17; i++) {
    sheet.setColumnWidth(i, 60);
  }
}

function setupTdnetRaw(ss) {
  const sheet = ss.getSheetByName('TDNET_RAW');
  sheet.clear();

  // ヘッダー
  const headers = ['code', 'date', 'title', 'url'];
  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange(1, 1, 1, headers.length);
  headerRange.setBackground('#6aa84f');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 列幅調整
  sheet.setColumnWidth(1, 60);   // code
  sheet.setColumnWidth(2, 100);  // date
  sheet.setColumnWidth(3, 500);  // title
  sheet.setColumnWidth(4, 200);  // url
}

function setupEventABuyback(ss) {
  const sheet = ss.getSheetByName('EVENT_A_BUYBACK');
  sheet.clear();

  // ヘッダー
  const headers = ['code', 'title', 'E_override', 'E_row'];
  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);

  // A2: TDNET_RAWからcode/titleを抽出するFILTER式
  sheet.getRange('A2').setFormula(
    '=IFERROR(FILTER({IFERROR(VALUE(TDNET_RAW!$A$2:$A$2000),),TDNET_RAW!$C$2:$C$2000},TDNET_RAW!$A$2:$A$2000<>"",REGEXMATCH(TDNET_RAW!$C$2:$C$2000,"自己株式|自社株|消却|ToSTNeT")),{"",""})'
  );

  // D2: E_row自動判定
  sheet.getRange('D2').setFormula(
    '=ARRAYFORMULA(IF(A2:A="","",IF(C2:C<>"",C2:C,IF(REGEXMATCH(B2:B,"中止|取消|終了|完了|取得結果|取得終了"),0,IF(REGEXMATCH(B2:B,"取得状況|進捗"),2,IF(REGEXMATCH(B2:B,"自己株式の取得|自己株式取得|取得に係る事項|取得枠|自己株式の買付|ToSTNeT"),2,IF(REGEXMATCH(B2:B,"消却"),1,0)))))))'
  );

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange(1, 1, 1, headers.length);
  headerRange.setBackground('#e69138');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // E_override列の書式（手動入力エリア）
  sheet.getRange('C1').setBackground('#fff2cc');
  sheet.getRange('C1').setFontColor('#b45f06');

  // 列幅調整
  sheet.setColumnWidth(1, 60);   // code
  sheet.setColumnWidth(2, 500);  // title
  sheet.setColumnWidth(3, 80);   // E_override
  sheet.setColumnWidth(4, 60);   // E_row
}

function setupEventCHolder(ss) {
  const sheet = ss.getSheetByName('EVENT_C_HOLDER');
  sheet.clear();

  // ヘッダー
  sheet.getRange('A1').setValue('code');

  // A2: 大量保有の自動抽出
  sheet.getRange('A2').setFormula(
    '=IFERROR(SORT(UNIQUE(FILTER(IFERROR(VALUE(TDNET_RAW!$A$2:$A$2000),),TDNET_RAW!$A$2:$A$2000<>"",REGEXMATCH(TDNET_RAW!$C$2:$C$2000,"大量保有|変更報告|5%|大量保有報告書|変更報告書")))),"")'
  );

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange('A1');
  headerRange.setBackground('#9900ff');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 列幅調整
  sheet.setColumnWidth(1, 80);
}

function setupEventBParent(ss) {
  const sheet = ss.getSheetByName('EVENT_B_PARENT');
  sheet.clear();

  // ヘッダー
  sheet.getRange('A1').setValue('code');

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange('A1');
  headerRange.setBackground('#3d85c6');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 説明コメント
  sheet.getRange('B1').setValue('← 親子上場の子会社コードを手動で貼る');
  sheet.getRange('B1').setFontColor('#999999');
  sheet.getRange('B1').setFontStyle('italic');

  // 列幅調整
  sheet.setColumnWidth(1, 80);
  sheet.setColumnWidth(2, 300);
}

function setupEventDProgress(ss) {
  const sheet = ss.getSheetByName('EVENT_D_PROGRESS');
  sheet.clear();

  // ヘッダー
  sheet.getRange('A1').setValue('code');

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // ヘッダー書式
  const headerRange = sheet.getRange('A1');
  headerRange.setBackground('#cc0000');
  headerRange.setFontColor('#ffffff');
  headerRange.setFontWeight('bold');

  // 説明コメント
  sheet.getRange('B1').setValue('← 進捗率が異常に高いコードを手動で貼る');
  sheet.getRange('B1').setFontColor('#999999');
  sheet.getRange('B1').setFontStyle('italic');

  // 列幅調整
  sheet.setColumnWidth(1, 80);
  sheet.setColumnWidth(2, 300);
}

function setupPickupA(ss) {
  const sheet = ss.getSheetByName('PICKUP_A');
  sheet.clear();

  // QUERY式
  sheet.getRange('A1').setFormula(
    '=IFERROR(QUERY(UNIVERSE!A:Q,"select * where Col14=1 limit 50",1),{"code","name","sector","market","PBR","PER","自己資本比率","純有利子負債/時価総額","memo","A_E2?","B_flag","C_flag","D_flag","A_hit","B_hit","C_hit","D_hit"})'
  );

  // ヘッダー固定（QUERYの結果が出た後に適用される）
  sheet.setFrozenRows(1);

  // 列幅調整
  sheet.setColumnWidth(1, 60);
  sheet.setColumnWidth(2, 150);
}

function setupPickupC(ss) {
  const sheet = ss.getSheetByName('PICKUP_C');
  sheet.clear();

  // QUERY式
  sheet.getRange('A1').setFormula(
    '=IFERROR(QUERY(UNIVERSE!A:Q,"select * where Col16=1 limit 50",1),{"code","name","sector","market","PBR","PER","自己資本比率","純有利子負債/時価総額","memo","A_E2?","B_flag","C_flag","D_flag","A_hit","B_hit","C_hit","D_hit"})'
  );

  // ヘッダー固定
  sheet.setFrozenRows(1);

  // 列幅調整
  sheet.setColumnWidth(1, 60);
  sheet.setColumnWidth(2, 150);
}

function insertTestData(ss) {
  // UNIVERSEにテストデータ
  const universeSheet = ss.getSheetByName('UNIVERSE');
  const universeTestData = [
    // code, name, sector, market, PBR, PER, 自己資本比率, 純有利子負債/時価総額
    [7203, 'トヨタ自動車', '輸送用機器', 'プライム', 0.75, 10.5, 55, -10],
    [6758, 'ソニーグループ', '電気機器', 'プライム', 1.2, 15.2, 45, 5],
    [8306, '三菱UFJ', '銀行業', 'プライム', 0.6, 8.3, 60, -5],
    [9984, 'ソフトバンクG', '情報通信', 'プライム', 1.5, 20.1, 30, 15],
    [4502, '武田薬品', '医薬品', 'プライム', 0.9, 12.4, 52, 0]
  ];
  universeSheet.getRange(2, 1, universeTestData.length, universeTestData[0].length).setValues(universeTestData);

  // TDNET_RAWにテストデータ
  const tdnetSheet = ss.getSheetByName('TDNET_RAW');
  const tdnetTestData = [
    // code, date, title, url
    [7203, '2026-01-10', '自己株式の取得に係る事項の決定に関するお知らせ', 'https://example.com/1'],
    [7203, '2026-01-08', '自己株式の取得状況に関するお知らせ', 'https://example.com/2'],
    [8306, '2026-01-09', '自己株式取得枠設定のお知らせ', 'https://example.com/3'],
    [8306, '2026-01-07', '大量保有報告書の提出に関するお知らせ', 'https://example.com/4'],
    [6758, '2026-01-06', '大量保有報告書（変更報告書）の提出に関するお知らせ', 'https://example.com/5'],
    [4502, '2026-01-05', '自己株式の消却に関するお知らせ', 'https://example.com/6'],
    [9984, '2026-01-04', '2025年3月期 第3四半期決算短信', 'https://example.com/7']
  ];
  tdnetSheet.getRange(2, 1, tdnetTestData.length, tdnetTestData[0].length).setValues(tdnetTestData);

  // EVENT_B_PARENTにテストデータ（親子上場の例）
  const parentSheet = ss.getSheetByName('EVENT_B_PARENT');
  parentSheet.getRange('A2').setValue(6758);

  // EVENT_D_PROGRESSにテストデータ（進捗率高の例）
  const progressSheet = ss.getSheetByName('EVENT_D_PROGRESS');
  progressSheet.getRange('A2').setValue(9984);
}

/**
 * テストデータを削除（本番運用前に実行）
 */
function clearTestData() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // UNIVERSEのデータ削除（ヘッダーと数式は残す）
  const universeSheet = ss.getSheetByName('UNIVERSE');
  universeSheet.getRange('A2:I2000').clearContent();

  // TDNET_RAWのデータ削除
  const tdnetSheet = ss.getSheetByName('TDNET_RAW');
  tdnetSheet.getRange('A2:D2000').clearContent();

  // EVENT_B_PARENTのデータ削除
  const parentSheet = ss.getSheetByName('EVENT_B_PARENT');
  parentSheet.getRange('A2:A2000').clearContent();

  // EVENT_D_PROGRESSのデータ削除
  const progressSheet = ss.getSheetByName('EVENT_D_PROGRESS');
  progressSheet.getRange('A2:A2000').clearContent();

  SpreadsheetApp.getUi().alert('テストデータを削除しました。\n本番データを貼り付けてください。');
}

/**
 * メニューを追加
 */
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu('📊 銘柄スクリーナー')
    .addItem('🔧 テンプレート作成', 'setupTemplate')
    .addItem('🗑️ テストデータ削除', 'clearTestData')
    .addSeparator()
    .addItem('📖 使い方を表示', 'showUsage')
    .addToUi();
}

/**
 * 使い方を表示
 */
function showUsage() {
  const message = `
【毎日の更新手順】

1. UNIVERSEシートの更新
   - バフェットコードなどから銘柄リストを取得
   - A列〜H列のデータを貼り替え
   - J〜Q列は自動計算（触らない）

2. TDNET_RAWシートの更新
   - TDnetから最新の適時開示一覧を取得
   - code(A列), title(C列)の位置を確認して貼り付け

3. 自動更新を確認
   - EVENT_A_BUYBACK: 自己株買い関連が自動抽出
   - EVENT_C_HOLDER: 大量保有関連が自動抽出
   - UNIVERSE: J〜Q列のフラグが自動更新

4. 結果確認
   - PICKUP_A: A_hit=1（自己株買い当たり）
   - PICKUP_C: C_hit=1（大量保有当たり）

【手動シート】
- EVENT_B_PARENT: 親子上場コードを手動登録
- EVENT_D_PROGRESS: 高進捗コードを手動登録

【閾値変更】
- SETTINGSシートで各種閾値を調整可能
`;
  SpreadsheetApp.getUi().alert('使い方', message, SpreadsheetApp.getUi().ButtonSet.OK);
}
