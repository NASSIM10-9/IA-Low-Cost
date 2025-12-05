/**
 * Error Boundary pour capturer les erreurs React et afficher un message convivial
 */
import React from 'react';
import './ErrorBoundary.css';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    console.error('Error Boundary capturé:', error, errorInfo);
    this.setState({
      error,
      errorInfo
    });
  }

  handleReload = () => {
    window.location.reload();
  };

  handleReset = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
  };

  render() {
    if (this.state.hasError) {
      const { language = 'fr' } = this.props;
      
      return (
        <div className="error-boundary">
          <div className="error-content">
            <div className="error-icon">⚠️</div>
            <h1>
              {language === 'fr' 
                ? 'Oups ! Une erreur est survenue' 
                : 'عذراً! حدث خطأ'}
            </h1>
            <p>
              {language === 'fr'
                ? 'L\'application a rencontré une erreur. Ne vous inquiétez pas, vos données sont sauvegardées localement.'
                : 'واجه التطبيق خطأ. لا تقلق، تم حفظ بياناتك محلياً.'}
            </p>
            
            {process.env.NODE_ENV === 'development' && this.state.error && (
              <details className="error-details">
                <summary>
                  {language === 'fr' ? 'Détails techniques' : 'التفاصيل التقنية'}
                </summary>
                <pre>{this.state.error.toString()}</pre>
                {this.state.errorInfo && (
                  <pre>{this.state.errorInfo.componentStack}</pre>
                )}
              </details>
            )}

            <div className="error-actions">
              <button onClick={this.handleReset} className="btn-retry">
                {language === 'fr' ? 'Réessayer' : 'إعادة المحاولة'}
              </button>
              <button onClick={this.handleReload} className="btn-reload">
                {language === 'fr' ? 'Recharger la page' : 'إعادة تحميل الصفحة'}
              </button>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;

