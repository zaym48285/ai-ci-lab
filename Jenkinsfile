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
    stage('Test') {
      steps {
        // LOW risk: core tests only; otherwise the full suite
        sh '''
          . .venv/bin/activate
          flake8 app tests --max-line-length 100
          if [ "$RISK" = "LOW" ]; then
            python -m pytest tests -m core -v
          else
            python -m pytest tests -v
          fi
        '''
      }
    }
    stage('Performance Gate') {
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
      archiveArtifacts artifacts: 'risk_comment.md, quarantine.txt', allowEmptyArchive: true
    }
  }
}
