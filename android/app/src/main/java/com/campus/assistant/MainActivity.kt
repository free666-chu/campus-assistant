package com.campus.assistant

import android.annotation.SuppressLint
import android.graphics.Bitmap
import android.os.Bundle
import android.view.Menu
import android.view.MenuItem
import android.view.View
import android.webkit.WebChromeClient
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.EditText
import android.widget.ProgressBar
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.edit

/**
 * 校园助手 —— 学习通 + 到梦空间 一体化安卓客户端。
 * 用 WebView 加载电脑端「校园助手」服务（http://电脑IP:8765/）。
 * 首次打开或地址变化时，在右上角菜单「设置地址」里填电脑的地址。
 */
class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    private lateinit var progressBar: ProgressBar

    private val prefs by lazy { getSharedPreferences("config", MODE_PRIVATE) }
    private val defaultUrl = "http://10.70.212.171:8765/"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        webView = findViewById(R.id.webView)
        progressBar = findViewById(R.id.progressBar)
        setupWebView()
        loadServer()
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun setupWebView() {
        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            cacheMode = WebSettings.LOAD_DEFAULT
            useWideViewPort = true
            loadWithOverviewMode = true
            setSupportZoom(true)
            builtInZoomControls = true
            displayZoomControls = false
            textZoom = 100
        }
        webView.webViewClient = object : WebViewClient() {
            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                progressBar.visibility = View.VISIBLE
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                progressBar.visibility = View.GONE
            }

            override fun onReceivedError(
                view: WebView?,
                errorCode: Int,
                description: String?,
                failingUrl: String?
            ) {
                progressBar.visibility = View.GONE
                if (errorCode == WebViewClient.ERROR_HOST_LOOKUP ||
                    errorCode == WebViewClient.ERROR_CONNECT ||
                    errorCode == WebViewClient.ERROR_TIMEOUT
                ) {
                    view?.loadDataWithBaseURL(
                        null,
                        "<h3>无法连接电脑端服务</h3><p>请确认：</p>" +
                            "<p>1. 电脑端「校园助手」已启动；</p>" +
                            "<p>2. 手机与电脑在同一 Wi-Fi；</p>" +
                            "<p>3. 右上角「设置地址」里的地址正确。</p>",
                        "text/html", "utf-8", null
                    )
                }
            }
        }
        webView.webChromeClient = WebChromeClient()
    }

    private fun currentUrl(): String =
        prefs.getString("server_url", defaultUrl)?.takeIf { it.isNotBlank() } ?: defaultUrl

    private fun loadServer() {
        webView.loadUrl(currentUrl())
    }

    private fun setServerUrl() {
        val input = EditText(this)
        input.setText(currentUrl())
        input.setSelection(input.text.length)
        AlertDialog.Builder(this)
            .setTitle("设置服务器地址")
            .setMessage("填写电脑端「校园助手」的地址（含 http:// 和端口）")
            .setView(input)
            .setPositiveButton("保存") { _, _ ->
                var url = input.text.toString().trim()
                if (url.isEmpty()) return@setPositiveButton
                if (!url.startsWith("http://") && !url.startsWith("https://")) {
                    url = "http://$url"
                }
                prefs.edit { putString("server_url", url) }
                webView.loadUrl(url)
                Toast.makeText(this, "已保存：$url", Toast.LENGTH_SHORT).show()
            }
            .setNegativeButton("取消", null)
            .show()
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        menu.add(0, MENU_REFRESH, 0, "刷新")
        menu.add(0, MENU_HOME, 1, "回首页")
        menu.add(0, MENU_SETTINGS, 2, "设置地址")
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        return when (item.itemId) {
            MENU_REFRESH -> { webView.reload(); true }
            MENU_HOME -> { webView.loadUrl(currentUrl()); true }
            MENU_SETTINGS -> { setServerUrl(); true }
            else -> super.onOptionsItemSelected(item)
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        if (webView.canGoBack()) webView.goBack() else super.onBackPressed()
    }

    companion object {
        private const val MENU_REFRESH = 1
        private const val MENU_HOME = 2
        private const val MENU_SETTINGS = 3
    }
}
