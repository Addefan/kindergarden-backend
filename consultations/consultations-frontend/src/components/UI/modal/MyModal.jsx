import React from "react";

const MyModal = ({children, ...props}) => {
    if (!props.show) {
        return null;
    }
    return (
        <div>
            <div className="modal modal-lg fade show d-block" tabIndex="-1" onClick={() => props.handleClose(false)}>
                <div className="modal-dialog" onClick={(e) => e.stopPropagation()}>
                    <div className="modal-content">
                        <div className="modal-header">
                            <h5 className="modal-title">{props.title}</h5>
                            <button type="button" className="btn-close" data-bs-dismiss="modal" aria-label="Close" onClick={() => props.handleClose(false)}></button>
                        </div>
                        <div className="modal-body">{children.child1}</div>
                        {children?.child2 &&
                            <div className={`modal-footer d-flex ${children?.child3 ? "justify-content-between" : "justify-content-start"}`}>
                                {children.child2}
                                {children?.child3}
                            </div>
                        }
                    </div>
                </div>
            </div>
        </div>
    )
}
export default MyModal