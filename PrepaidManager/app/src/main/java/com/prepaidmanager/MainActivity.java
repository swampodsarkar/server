package com.prepaidmanager;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.Bitmap;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.print.PrintAttributes;
import android.print.PrintDocumentAdapter;
import android.print.PrintManager;
import android.view.KeyEvent;
import android.view.View;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout;

import com.prepaidmanager.api.DescoClient;
import com.prepaidmanager.api.NescoClient;
import com.prepaidmanager.utils.NetworkUtils;
import com.prepaidmanager.utils.PrefsManager;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

public class MainActivity extends AppCompatActivity {

    private WebView webView;
    private ProgressBar progressBar;
    private SwipeRefreshLayout swipeRefresh;
    private FrameLayout loadingOverlay;
    private LinearLayout loginLayout;
    private LinearLayout contentLayout;
    private PrefsManager prefs;
    private Handler handler = new Handler();
    private String currentProvider = "nesco";
    private String serverUrl = "http://127.0.0.1:8000";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        prefs = new PrefsManager(this);
        initViews();
        setupWebView();

        if (prefs.isLoggedIn()) {
            currentProvider = prefs.getProvider();
            loadWebApp();
        } else {
            showLoginScreen();
        }
    }

    private void initViews() {
        webView = findViewById(R.id.webview);
        progressBar = findViewById(R.id.progress_bar);
        swipeRefresh = findViewById(R.id.swipe_refresh);
        loadingOverlay = findViewById(R.id.loading_overlay);
        loginLayout = findViewById(R.id.login_layout);
        contentLayout = findViewById(R.id.content_layout);

        swipeRefresh.setOnRefreshListener(() -> webView.reload());
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void setupWebView() {
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setLoadWithOverviewMode(true);
        settings.setUseWideViewPort(true);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setGeolocationEnabled(false);
        settings.setSavePassword(false);
        settings.setSaveFormData(false);

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            settings.setSafeBrowsingEnabled(true);
        }

        webView.setWebViewClient(new SecureWebViewClient());
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                progressBar.setProgress(newProgress);
                progressBar.setVisibility(newProgress < 100 ? View.VISIBLE : View.GONE);
            }
        });

        webView.setOnKeyListener((v, keyCode, event) -> {
            if (event.getAction() == KeyEvent.ACTION_DOWN && keyCode == KeyEvent.KEYCODE_BACK) {
                if (webView.canGoBack()) {
                    webView.goBack();
                    return true;
                }
            }
            return false;
        });

        // Security: disable long-press context menu
        webView.setOnLongClickListener(v -> true);
    }

    private void showLoginScreen() {
        loadingOverlay.setVisibility(View.GONE);
        loginLayout.setVisibility(View.VISIBLE);
        contentLayout.setVisibility(View.GONE);

        findViewById(R.id.btn_nesco).setOnClickListener(v -> selectProvider("nesco"));
        findViewById(R.id.btn_desco).setOnClickListener(v -> selectProvider("desco"));
        findViewById(R.id.btn_login).setOnClickListener(v -> attemptLogin());

        // Check for saved login
        String saved = prefs.getAccountNumber();
        if (saved != null && !saved.isEmpty()) {
            findViewById(R.id.input_account).setVisibility(View.GONE);
            findViewById(R.id.btn_login).setVisibility(View.GONE);
            findViewById(R.id.txt_logged_in).setVisibility(View.VISIBLE);
            findViewById(R.id.txt_logged_in).setText("Account: " + saved);
            findViewById(R.id.btn_switch).setVisibility(View.VISIBLE);
            findViewById(R.id.btn_switch).setOnClickListener(v -> logout());
            loadWebApp();
        }
    }

    private void selectProvider(String provider) {
        currentProvider = provider;
        findViewById(R.id.btn_nesco).setAlpha(provider.equals("nesco") ? 1f : 0.5f);
        findViewById(R.id.btn_desco).setAlpha(provider.equals("desco") ? 1f : 0.5f);
    }

    private void attemptLogin() {
        String account = ((TextView) findViewById(R.id.input_account)).getText().toString().trim();
        if (account.isEmpty()) {
            Toast.makeText(this, "Enter account number", Toast.LENGTH_SHORT).show();
            return;
        }

        loadingOverlay.setVisibility(View.VISIBLE);
        String provider = currentProvider;

        new Thread(() -> {
            try {
                boolean valid = validateAccount(provider, account);
                runOnUiThread(() -> {
                    loadingOverlay.setVisibility(View.GONE);
                    if (valid) {
                        prefs.saveLogin(account, provider);
                        loadWebApp();
                    } else {
                        Toast.makeText(MainActivity.this, "Account not found", Toast.LENGTH_SHORT).show();
                    }
                });
            } catch (Exception e) {
                runOnUiThread(() -> {
                    loadingOverlay.setVisibility(View.GONE);
                    showServerSetupDialog();
                });
            }
        }).start();
    }

    private boolean validateAccount(String provider, String account) throws Exception {
        String urlStr;
        if (provider.equals("desco")) {
            urlStr = "https://prepaid.desco.org.bd/api/tkdes/customer/getBalance?accountNo=" + account;
        } else {
            urlStr = "http://127.0.0.1:8000/api/nesco/balance?customer=" + account;
        }

        URL url = new URL(urlStr);
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        conn.setConnectTimeout(10000);
        conn.setReadTimeout(10000);
        int code = conn.getResponseCode();

        if (code == 200) {
            BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()));
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) sb.append(line);
            reader.close();

            JSONObject json = new JSONObject(sb.toString());
            return json.optBoolean("ok", false);
        }
        return false;
    }

    private void loadWebApp() {
        loginLayout.setVisibility(View.GONE);
        contentLayout.setVisibility(View.VISIBLE);
        loadingOverlay.setVisibility(View.VISIBLE);

        String savedAccount = prefs.getAccountNumber();
        String savedProvider = prefs.getProvider();

        // First try local server, if not available try direct API mode
        checkServerAndLoad(savedAccount, savedProvider);
    }

    private void checkServerAndLoad(String account, String provider) {
        new Thread(() -> {
            try {
                URL url = new URL("http://127.0.0.1:8000/");
                HttpURLConnection conn = (HttpURLConnection) url.openConnection();
                conn.setConnectTimeout(3000);
                conn.setReadTimeout(3000);
                int code = conn.getResponseCode();
                conn.disconnect();

                runOnUiThread(() -> {
                    if (code == 200) {
                        webView.loadUrl("http://127.0.0.1:8000/?provider=" + provider + "&account=" + account);
                    } else {
                        showServerSetupDialog();
                    }
                });
            } catch (Exception e) {
                runOnUiThread(this::showServerSetupDialog);
            }
        }).start();
    }

    private void showServerSetupDialog() {
        loadingOverlay.setVisibility(View.GONE);
        new AlertDialog.Builder(this)
                .setTitle("Server Required")
                .setMessage("Start the Python server first:\n\npython -m uvicorn web_app.main:app --host 0.0.0.0 --port 8000\n\nMake sure your phone and PC are on the same WiFi network. Use your PC's IP address instead of 127.0.0.1.")
                .setPositiveButton("Retry", (d, w) -> loadWebApp())
                .setNegativeButton("Exit", (d, w) -> finish())
                .setCancelable(false)
                .show();
    }

    @Override
    public void onBackPressed() {
        if (webView.canGoBack()) {
            webView.goBack();
        } else {
            new AlertDialog.Builder(this)
                    .setTitle("Exit")
                    .setMessage("Do you want to logout?")
                    .setPositiveButton("Logout", (d, w) -> logout())
                    .setNegativeButton("Cancel", null)
                    .show();
        }
    }

    private void logout() {
        prefs.clearLogin();
        recreate();
    }

    private class SecureWebViewClient extends WebViewClient {
        @Override
        public void onPageStarted(WebView view, String url, Bitmap favicon) {
            super.onPageStarted(view, url, favicon);
            loadingOverlay.setVisibility(View.VISIBLE);
        }

        @Override
        public void onPageFinished(WebView view, String url) {
            super.onPageFinished(view, url);
            loadingOverlay.setVisibility(View.GONE);
            swipeRefresh.setRefreshing(false);
            progressBar.setVisibility(View.GONE);
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
            String url = request.getUrl().toString();
            if (url.startsWith("http://") || url.startsWith("https://")) {
                view.loadUrl(url);
            }
            return true;
        }

        @Override
        public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
            super.onReceivedError(view, errorCode, description, failingUrl);
            loadingOverlay.setVisibility(View.GONE);
            if (!failingUrl.equals("about:blank")) {
                showServerSetupDialog();
            }
        }
    }
}
