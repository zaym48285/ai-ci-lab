pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        // Every sh step is a new shell, so the venv is activated in each one
        sh '''
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -r requirements.txt
        '''
      }
    }
    stage('Risk Score') {
      steps {
        // Fetch main so the diff has something to compare against
        sh '''
          . .venv/bin/activate
          git fetch origin main:refs/remotes/origin/main
          python ml/generate_history.py
          python ml/train.py
          python ml/predict_risk.py origin/main
          python ml/flaky.py
        '''
        script {
          env.RISK = readFile('risk_level.txt').trim()
        }
        echo "Risk level: ${env.RISK}"
      }
    }
    stage('Checks') {
      // Lint and tests run at the same time
      parallel {
        stage('Lint') {
          steps {
            sh '''
              . .venv/bin/activate
              flake8 app tests --max-line-length 100
            '''
          }
        }
        stage('Tests') {
          steps {
            // LOW risk: core tests only; otherwise the full suite
            sh '''
              . .venv/bin/activate
              if [ "$RISK" = "LOW" ]; then
                python -m pytest tests -m core -v
              else
                python -m pytest tests -v
              fi
            '''
          }
        }
      }
    }
    stage('Performance Gate') {
      // Only for pull requests (CHANGE_ID is set)
      when { changeRequest() }
      // Jenkins-only limits: this local Docker container times ~2 ms runs very noisily
      // (up to +54% p95 / +52% p99 on unchanged code), so timing limits are wider here.
      // Memory is deterministic and keeps the normal 15%. GitHub Actions keeps 10/20/15%.
      environment {
        P95_MAX_REGRESSION = '0.50'
        P99_MAX_REGRESSION = '1.00'
        MEM_MAX_REGRESSION = '0.15'
      }
      steps {
        // Baseline from main's app/, then restore ours and measure it
        sh '''
          . .venv/bin/activate
          git checkout origin/main -- app
          python -m perf.measure perf/baseline.json
          git checkout HEAD -- app
          python -m perf.measure perf/current.json
          python perf/perf_gate.py
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'quarantine.txt, risk_comment.md', allowEmptyArchive: true
    }
    failure {
      // Print the risk report and the quarantine list to the console
      script {
        ['risk_comment.md', 'quarantine.txt'].each { f ->
          if (fileExists(f)) {
            echo "----- ${f} -----\n" + readFile(f)
          } else {
            echo "----- ${f}: not created -----"
          }
        }
      }
    }
  }
}
