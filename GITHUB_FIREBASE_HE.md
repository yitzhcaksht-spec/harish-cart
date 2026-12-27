# מדריך הקמה מלא מהטלפון — GitHub Pages + Firebase (ללא מחשב)

## שלב 1: העלאה ל-GitHub מהטלפון (2 דקות)
1. היכנסו ל-`github.com` בדפדפן הטלפון (התחברו או פתחו חשבון חינמי).
2. לחצו **+** → **New repository**, תנו לו שם כמו `harish-cart`, ובחרו **Public** (חובה למסלול GitHub Pages החינמי).
3. חלצו את קובץ ה-ZIP בטלפון, ולחצו בריפו על **Add file → Upload files**.
4. העלו את כל הקבצים והתיקיות (`index.html`, `manifest.json`, `sw.js`, `css/`, `js/`).
5. היכנסו ל-**Settings → Pages**, בחרו `main` ותיקייה `/ (root)`, ולחצו **Save**.
6. תוך דקה תקבלו קישור קבוע לאפליקציה:
   `https://<username>.github.io/harish-cart/`

## שלב 2: סנכרון חי בין 2 טלפונים עם Firebase (3 דקות, חינמי)
1. היכנסו ל-`console.firebase.google.com` מהטלפון ולחצו **Create a project**.
2. מתוך הפרויקט בחרו **Build → Firestore Database → Create database** (התחילו באזור `eur3` אירופה).
3. בהגדרות **Rules** ב-Firestore הדביקו את החוק הבא ולחצו **Publish**:
```text
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /lists/{listToken} {
      allow read, write: if listToken.size() >= 16;
    }
  }
}
```
4. לכו ל-**Project Settings** (סמל גלגל השיניים) → **Your apps** → אייקון **`</>` (Web)** → רשמו אפליקציה וקבלו את אובייקט ה-`firebaseConfig`.
5. חזרו לריפו ב-GitHub מהטלפון, פתחו את הקובץ `js/firebase-config.js`, לחצו על סמל העיפרון (Edit), הדביקו את הערכים בתוך `FIREBASE_CONFIG`, ולחצו **Commit changes**.

זהו! תוך כדקה כל שינוי שיתבצע בטלפון אחד יופיע מיד בטלפון השני דרך הקישור הפרטי (`?list=...`), בלי Cloudflare, בלי טרמינל ובלי מחשב.

## שדרוג אופציונלי — קיצור נתיבים ל-GitHub Pages
הקובץ `index.html` וה-`manifest.json` כבר הותאמו עם נתיבים יחסיים (`./`) כדי שיעבדו חלק גם תחת תת-כתובת כמו `username.github.io/harish-cart/`.
